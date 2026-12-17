"""Verify chat remains source-grounded when the model service is unavailable."""

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda

from knowledgehub.api.main import app
from knowledgehub.core.exceptions import PermissionDeniedError
from knowledgehub.retrieval.rag import RAGService
from knowledgehub.retrieval.local_search import local_answer
from knowledgehub.retrieval.schemas import AnswerCitation, GroundedAnswer, SelectedEvidenceAnswer


class ChatFallbackTests(unittest.TestCase):
    def test_invalid_quote_recovers_with_authorised_source_ids(self):
        document = Document(
            page_content="The policy covers accidental damage subject to exclusions.",
            metadata={"document_id": "POL-001", "page": 1, "chunk_id": "one",
                      "source_type": "policy", "access_level": "shared"},
        )
        restricted = Document(
            page_content="Restricted reviewer information.",
            metadata={"document_id": "PRIVATE", "page": 1, "access_level": "claims_reviewer"},
        )
        initial = GroundedAnswer(answer="Unverified answer", abstained=False, citations=[
            AnswerCitation(document_id="POL-001", page=1, quote="Every loss is covered")
        ])
        def select(prompt):
            self.assertNotIn("Restricted reviewer information", str(prompt))
            return SelectedEvidenceAnswer(answer="Accidental damage is subject to exclusions.",
                                          abstained=False, evidence_ids=["S1"])
        model = type("SampleModel", (), {
            "with_structured_output": lambda self, schema: RunnableLambda(
                select if schema is SelectedEvidenceAnswer else lambda _: initial
            )
        })()
        service = RAGService(vector_store=object())
        with patch.object(service, "build_retriever", return_value=RunnableLambda(lambda _: [document, restricted])), \
             patch("knowledgehub.retrieval.rag.get_chat_model", return_value=model), \
             patch("knowledgehub.retrieval.rag.with_gemini_retry", side_effect=lambda chain: chain):
            result = service.answer("What damage is covered?", "claims_officer")
        self.assertEqual(result["mode"], "source_id_recovery")
        self.assertEqual(result["citations"][0]["quoted_text"], document.page_content)
        self.assertNotIn("Unverified answer", result["answer"])

    def test_unknown_recovery_ids_keep_excerpt_fallback(self):
        document = Document(
            page_content="The checklist requires accident photographs for review.",
            metadata={"document_id": "SOP-002", "page": 1, "access_level": "shared"},
        )
        initial = GroundedAnswer(answer="Unverified answer", abstained=False, citations=[
            AnswerCitation(document_id="SOP-002", page=1, quote="No photographs needed")
        ])
        model = type("SampleModel", (), {
            "with_structured_output": lambda self, schema: RunnableLambda(
                lambda _: SelectedEvidenceAnswer(answer="Unverified answer", abstained=False,
                                                 evidence_ids=["S999"])
                if schema is SelectedEvidenceAnswer else initial
            )
        })()
        service = RAGService(vector_store=object())
        with patch.object(service, "build_retriever", return_value=RunnableLambda(lambda _: [document])), \
             patch("knowledgehub.retrieval.rag.get_chat_model", return_value=model), \
             patch("knowledgehub.retrieval.rag.with_gemini_retry", side_effect=lambda chain: chain):
            result = service.answer("What photographs are required?", "claims_officer")
        self.assertEqual(result["mode"], "verified_excerpts")
        self.assertNotIn("Unverified answer", result["answer"])

    def test_comprehensive_policy_question_returns_policy_passages(self):
        result = local_answer("What does the comprehensive motor policy cover?", "claims_officer")
        self.assertFalse(result["abstained"])
        self.assertTrue(result["citations"])
        self.assertTrue(all(c["document_id"] == "POL-001" for c in result["citations"]))
        self.assertIn("accidental loss", result["answer"])

    def test_embedding_failure_can_use_grounded_lexical_rag(self):
        document = Document(
            page_content="The checklist requires accident photographs.",
            metadata={"document_id": "SOP-002", "page": 1, "access_level": "shared"},
        )
        response = GroundedAnswer(
            answer="The checklist requires accident photographs.",
            abstained=False,
            citations=[AnswerCitation(document_id="SOP-002", page=1, quote="accident photographs")],
        )
        model = type("SampleModel", (), {
            "with_structured_output": lambda self, schema: RunnableLambda(lambda _: response)
        })()

        def failed_search(_):
            raise TimeoutError("embedding unavailable")

        service = RAGService(vector_store=object())
        with patch.object(service, "build_retriever", return_value=RunnableLambda(failed_search)), \
             patch("knowledgehub.retrieval.local_search.retrieve_local_documents", return_value=[document]), \
             patch("knowledgehub.retrieval.rag.get_chat_model", return_value=model), \
             patch("knowledgehub.retrieval.rag.with_gemini_retry", side_effect=lambda chain: chain):
            result = service.answer("What photographs are required?", "claims_officer")
        self.assertEqual(result["mode"], "local_bm25")
        self.assertTrue(result["citation_valid"])
        self.assertFalse(result["abstained"])
        self.assertEqual(result["citations"][0]["document_id"], "SOP-002")

    def test_network_failure_returns_authorised_excerpts(self):
        with patch.object(RAGService, "_answer", side_effect=TimeoutError("network unavailable")):
            with TestClient(app) as client:
                response = client.post(
                    "/chat",
                    headers={"X-Authenticated-Role": "claims_officer",
                             "X-Authenticated-User-ID": "test-user"},
                    json={"session_id": "fallback-test-session",
                          "question": "What evidence is required for a motor claim?"},
                )
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()
        self.assertEqual(result["mode"], "local_excerpts")
        self.assertTrue(result["citations"])
        self.assertTrue(all(c["quoted_text"] and c["page"] for c in result["citations"]))

    def test_unknown_role_fails_closed(self):
        with patch.object(RAGService, "_answer") as model:
            with self.assertRaises(PermissionDeniedError):
                RAGService(vector_store=object()).answer("policy", "unknown")
            model.assert_not_called()

    def test_unrelated_errors_are_not_hidden(self):
        with patch.object(RAGService, "_answer", side_effect=ValueError("invalid strategy")):
            with self.assertRaises(ValueError):
                RAGService(vector_store=object()).answer("policy", "claims_officer")


if __name__ == "__main__":
    unittest.main()
