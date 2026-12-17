"""Check Gemini using synthetic text only. No project documents are read."""

from knowledgehub.retrieval.gemini_client import get_chat_model
from knowledgehub.retrieval.rag import _service_notice
from knowledgehub.retrieval.schemas import GroundedAnswer
from knowledgehub.retrieval.vector_store import ChromaVectorStore


def main():
    checks = [
        ("Chat generation", lambda: get_chat_model().invoke("Reply with the word OK.")),
        ("Structured generation", lambda: get_chat_model().with_structured_output(GroundedAnswer).invoke(
            'Synthetic example only. Passage DEMO-001, page 1: The imaginary library opens at nine. '
            'Answer when it opens and cite the exact passage.'
        )),
        ("Query embedding", lambda: ChromaVectorStore()._dependencies()[1].embed_query(
            "Synthetic example: a blue square is a shape."
        )),
    ]
    failed = False
    for name, check in checks:
        try:
            check()
            print(f"{name}: OK")
        except Exception as exc:
            failed = True
            print(f"{name}: FAILED ({type(exc).__name__}). {_service_notice(exc)}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
