"""Offline checks for role access and source-grounded chat behaviour."""

import unittest
from unittest.mock import patch

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda

from knowledgehub.core.exceptions import PermissionDeniedError
from knowledgehub.retrieval.rag import RAGService, _verified_source
from knowledgehub.retrieval.schemas import AnswerCitation, GroundedAnswer
from knowledgehub.security.access_control import allowed_access_levels


class RoleExamples(unittest.TestCase):
    def test_pdf_quote_wrapping_and_page_recovery(self):
        source = Document(
            page_content="The policy requires\naccident photographs and “records”.",
            metadata={"document_id": "POL-001", "page": 2},
        )
        reference = AnswerCitation(document_id="POL-001", page=1,
                                   quote='requires accident photographs and "records"')
        self.assertIs(_verified_source(reference, [source]), source)
        another_page = Document(page_content=source.page_content,
                                metadata={"document_id": "POL-001", "page": 3})
        self.assertIsNone(_verified_source(reference, [source, another_page]))
        self.assertIsNone(_verified_source(
            AnswerCitation(document_id="POL-001", page=2, quote="guarantees payment"), [source]
        ))

    def test_role_scopes(self):
        self.assertNotIn("claims_reviewer", allowed_access_levels("claims_officer"))
        self.assertIn("claims_reviewer", allowed_access_levels("claims_reviewer"))
        with self.assertRaises(PermissionDeniedError):
            allowed_access_levels("unknown")

    def test_chat_checks_quotes(self):
        document = Document(
            page_content="The sample policy requires a review before an assessment can proceed.",
            metadata={"document_id": "POL-001", "page": 1, "chunk_id": "sample",
                      "title": "Sample policy", "source_type": "policy", "access_level": "shared"},
        )
        service = RAGService(vector_store=object())
        for quote, expected_mode in [
            ("requires a review", None),
            ("guarantees payment", "verified_excerpts"),
        ]:
            with self.subTest(quote=quote):
                answer = GroundedAnswer(
                    answer="The sample policy requires a review.",
                    abstained=False,
                    citations=[AnswerCitation(document_id="POL-001", page=1, quote=quote)],
                )
                model = type("SampleModel", (), {
                    "with_structured_output": lambda self, schema: RunnableLambda(lambda _: answer)
                })()
                with patch.object(service, "build_retriever", return_value=RunnableLambda(lambda _: [document])), \
                     patch("knowledgehub.retrieval.rag.get_chat_model", return_value=model), \
                     patch("knowledgehub.retrieval.rag.with_gemini_retry", side_effect=lambda chain: chain):
                    result = service.answer("What does the policy require?", role="claims_officer")
                self.assertEqual(result.get("mode"), expected_mode)
                self.assertFalse(result["abstained"])
                self.assertTrue(result["citation_valid"])
                if expected_mode:
                    self.assertNotIn("guarantees payment", result["answer"])
                    self.assertTrue(result["citations"])


if __name__ == "__main__":
    unittest.main()
