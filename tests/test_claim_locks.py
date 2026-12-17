"""Exercise claim availability, review locking and the local reset endpoint."""
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from knowledgehub.api.main import app
from knowledgehub.config.settings import get_settings
from knowledgehub.infrastructure.sqlite_store import ReviewStore

OFFICER = {"X-Authenticated-Role": "claims_officer", "X-Authenticated-User-ID": "test-user"}
REVIEWER = {"X-Authenticated-Role": "claims_reviewer", "X-Authenticated-User-ID": "test-user"}


class ClaimLockTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "SQLITE_DATABASE_PATH": str(Path(self.temp.name) / "test.sqlite3"),
            "ENVIRONMENT": "local", "CLAIMS_ENV": "local", "GEMINI_API_KEY": "",
        })
        self.env.start()
        get_settings.cache_clear()

    def tearDown(self):
        get_settings.cache_clear()
        self.env.stop()
        self.temp.cleanup()

    def test_approval_locks_claim_and_reset_restores_availability(self):
        report = {"coverage": {"coverage_result": "needs_review"}, "workflow_status": "ready_for_human_review"}
        with patch("knowledgehub.api.main.run_assessment", return_value=report) as assess, \
             patch("knowledgehub.api.main.resume_assessment", return_value={"review_decision": {"decision": "approve"}}) as resume, \
             TestClient(app) as client:
            available = client.get("/claims/available", headers=OFFICER).json()
            self.assertIn("CLM-1004", [c["claim_id"] for c in available])
            self.assertEqual(client.get("/claims/available", headers=REVIEWER).status_code, 403)
            draft = client.post("/claims/CLM-1004/assessment", headers=OFFICER)
            self.assertEqual(draft.status_code, 200, draft.text)
            rid = draft.json()["request_id"]
            self.assertNotIn("CLM-1004", [c["claim_id"] for c in client.get("/claims/available", headers=OFFICER).json()])
            self.assertEqual(client.get("/claims/CLM-1004", headers=OFFICER).status_code, 409)
            self.assertEqual(client.get("/claims/CLM-1004/draft", headers=OFFICER).json()["draft"]["request_id"], rid)
            self.assertEqual(client.post("/claims/CLM-1004/assessment", headers=OFFICER).status_code, 409)
            self.assertEqual(client.post("/claims/CLM-1004/assessment", headers=REVIEWER).status_code, 403)
            self.assertEqual(client.post("/claims/CLM-1004/assessment/stream", headers=OFFICER).status_code, 409)
            self.assertEqual(client.post(f"/claims/CLM-1004/assessment/{rid}/send-for-review", headers=OFFICER).status_code, 200)
            self.assertEqual(client.get("/claims/CLM-1004/draft", headers=OFFICER).status_code, 409)
            decision = client.post(f"/reviews/{rid}/decision", headers=REVIEWER, json={"decision": "approve"})
            self.assertEqual(decision.status_code, 200, decision.text)
            self.assertEqual(client.post(f"/reviews/{rid}/decision", headers=REVIEWER,
                                         json={"decision": "override", "reason": "change"}).status_code, 409)
            self.assertEqual(client.get("/reviews/pending", headers=REVIEWER).json(), [])
            record = client.get("/workflow/tracking", headers=REVIEWER).json()[0]
            self.assertEqual(record["status"], "reviewer_approved")
            self.assertEqual(record["assessment"]["coverage"]["coverage_result"], "needs_review")
            self.assertEqual(client.post("/workspace/reset", headers=OFFICER, json={"confirmation": "no"}).status_code, 400)
            self.assertEqual(client.post("/workspace/reset", headers=OFFICER, json={"confirmation": "RESET"}).status_code, 200)
            self.assertEqual(client.get("/workflow/tracking", headers=REVIEWER).json(), [])
            self.assertIn("CLM-1004", [c["claim_id"] for c in client.get("/claims/available", headers=OFFICER).json()])
            assess.assert_called_once()
            resume.assert_called_once()

    def test_reservation_is_atomic(self):
        store = ReviewStore()
        def reserve(request):
            try:
                store.reserve_assessment("CLM-1004", request)
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(reserve, ["request-one", "request-two"])), 1)
        with self.assertRaises(ValueError):
            store.reset_workspace()

    def test_stream_saves_a_draft_that_can_be_reviewed(self):
        with patch("knowledgehub.retrieval.rag.RAGService.retrieve", return_value=[]), \
             TestClient(app) as client:
            response = client.post("/claims/CLM-1004/assessment/stream", headers=OFFICER)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertIn('"event": "human_review_required"', response.text)
            draft = client.get("/claims/CLM-1004/draft", headers=OFFICER).json()["draft"]
            rid = draft["request_id"]
            self.assertEqual(draft["assessment"]["claim_id"], "CLM-1004")
            self.assertEqual(client.post(
                f"/claims/CLM-1004/assessment/{rid}/send-for-review", headers=OFFICER
            ).status_code, 200)
            decision = client.post(f"/reviews/{rid}/decision", headers=REVIEWER,
                                   json={"decision": "approve"})
            self.assertEqual(decision.status_code, 200, decision.text)

    def test_reset_disabled_in_production(self):
        with patch.dict(os.environ, {"ENVIRONMENT": "production"}):
            get_settings.cache_clear()
            with TestClient(app) as client:
                self.assertEqual(client.post("/workspace/reset", headers=OFFICER,
                                             json={"confirmation": "RESET"}).status_code, 403)
        get_settings.cache_clear()


if __name__ == "__main__":
    unittest.main()
