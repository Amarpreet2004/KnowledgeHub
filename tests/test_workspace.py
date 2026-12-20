"""Local checks that do not call Gemini or require a vector index."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from knowledgehub.config.settings import get_settings
from knowledgehub.services.data_repository import DataRepository
from knowledgehub.tools.claims_tools import ClaimsTools
from auth_helpers import demo_session_headers


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.environment = patch.dict(os.environ, {
            "SQLITE_DATABASE_PATH": str(Path(self.temp_dir.name) / "workspace.sqlite3"),
            "ENVIRONMENT": "local", "CLAIMS_ENV": "local",
            "GEMINI_API_KEY": "",
            "LANGSMITH_TRACING": "false",
        })
        self.environment.start()
        get_settings.cache_clear()

    def tearDown(self):
        get_settings.cache_clear()
        self.environment.stop()
        self.temp_dir.cleanup()

    def test_dataset_and_tools(self):
        self.assertEqual(DataRepository().validate_cross_references()["claims"], 10)
        tools = ClaimsTools()
        result = tools.lookup_policy_coverage("POLICY-5005", "2026-02-12", "side_mirror")
        self.assertEqual(result.coverage_result, "not_covered")
        estimate = tools.calculate_repair_estimate("front_bumper", "hatchback", "moderate")
        self.assertGreater(estimate.total_estimate_inr, 0)

    def test_review_lifecycle_without_model(self):
        from knowledgehub.api.main import app

        officer = demo_session_headers("officer")
        reviewer = demo_session_headers("reviewer")
        with TestClient(app) as client:
            self.assertEqual(client.get("/claims/CLM-1004").status_code, 401)
            draft = client.post("/claims/CLM-1004/assessment", headers=officer)
            self.assertEqual(draft.status_code, 200, draft.text)
            request_id = draft.json()["request_id"]
            submit = client.post(
                f"/claims/CLM-1004/assessment/{request_id}/send-for-review",
                headers=officer,
            )
            self.assertEqual(submit.status_code, 200)
            self.assertEqual(client.get("/reviews/pending", headers=officer).status_code, 403)
            pending = client.get("/reviews/pending", headers=reviewer)
            self.assertEqual(pending.json()[0]["request_id"], request_id)
            decision = client.post(
                f"/reviews/{request_id}/decision", headers=reviewer,
                json={"decision": "request_more_information"},
            )
            self.assertEqual(decision.status_code, 200, decision.text)
            history = client.get("/workflow/tracking", headers=reviewer).json()
            self.assertEqual(history[0]["review_events"][0]["decision"], "request_more_information")

    def test_document_ingestion(self):
        from knowledgehub.ingestion.chunking import chunk_documents
        from knowledgehub.ingestion.document_loader import load_pdf_documents

        pages = load_pdf_documents()
        chunks = chunk_documents(pages)
        self.assertEqual(len(pages), 23)
        self.assertTrue(chunks)
        self.assertEqual(len({chunk.metadata["chunk_id"] for chunk in chunks}), len(chunks))
        self.assertTrue(all(isinstance(chunk.metadata["page"], int) for chunk in chunks))


if __name__ == "__main__":
    unittest.main()
