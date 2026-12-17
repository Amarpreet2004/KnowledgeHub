"""Source excerpts for chat when the external model service is unavailable."""

from functools import lru_cache
import re

from knowledgehub.ingestion.chunking import chunk_documents
from knowledgehub.ingestion.document_loader import load_pdf_documents
from knowledgehub.security.access_control import filter_accessible_documents

_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "of", "on", "or", "the", "to", "what", "when", "which", "with",
    "does", "do", "how",
}
_WORD_FORMS = {"covers": "cover", "covered": "cover", "coverage": "cover",
               "policies": "policy", "requires": "require", "required": "require"}


def _tokens(text):
    return [_WORD_FORMS.get(word, word) for word in re.findall(r"[a-z0-9]+", text.lower())
            if word not in _STOP_WORDS]


@lru_cache(maxsize=1)
def _local_chunks():
    return chunk_documents(load_pdf_documents())


def retrieve_local_documents(question: str, role: str, limit: int = 8):
    """Rank authorised local chunks for use when vector search is unavailable."""
    from rank_bm25 import BM25Okapi

    documents = filter_accessible_documents(_local_chunks(), role)
    terms = _tokens(question)
    if not documents or not terms:
        return []
    corpus = [_tokens(doc.page_content) for doc in documents]
    scores = BM25Okapi(corpus).get_scores(terms)
    ranked = sorted(range(len(documents)), key=lambda i: scores[i], reverse=True)
    return [documents[i] for i in ranked if scores[i] > 0][:limit]


def search_excerpts(question: str, role: str, limit: int = 3):
    """Rank only authorised local PDF chunks and return verbatim citations."""
    documents = retrieve_local_documents(question, role, limit=max(limit * 4, 12))
    return excerpt_citations(question, documents, limit)


def excerpt_citations(question: str, documents, limit: int = 3):
    """Select passages directly from already-authorised source documents."""
    terms = set(_tokens(question))
    if not terms:
        return []
    documents = list(documents)
    named_documents = [
        doc for doc in documents
        if doc.metadata.get("title") and doc.metadata["title"].casefold() in question.casefold()
    ]
    if named_documents:
        documents = named_documents
    candidates = []
    for document in documents:
        metadata = document.metadata
        title_terms = set(_tokens(metadata.get("title") or ""))
        # PDF section headings often match the question more closely than the
        # actual answer. Rank substantive passages beneath those headings.
        sections = re.split(r"(?m)^\s*\d+\.\s+[^\n]+\n?", document.page_content)
        for section in sections:
            sentences = re.split(r"(?<=[.!?])\s+", section.strip())
            for start in range(len(sentences)):
                passage = " ".join(sentences[start:start + 2]).strip()
                if len(passage) > 500:
                    passage = sentences[start][:500].strip()
                words = set(_tokens(passage))
                overlap = len(terms & words)
                if len(passage.split()) < 8 or not overlap:
                    continue
                score = overlap + 2 * len(terms & title_terms)
                candidates.append((score, metadata, passage))
    citations = []
    seen = []
    for _, metadata, quote in sorted(candidates, key=lambda item: item[0], reverse=True):
        if any(quote in previous or previous in quote for previous in seen):
            continue
        citations.append({
            "document_id": metadata.get("document_id"),
            "title": metadata.get("title"),
            "source_type": metadata.get("source_type"),
            "page": metadata.get("page"),
            "chunk_id": metadata.get("chunk_id"),
            "quoted_text": quote,
        })
        seen.append(quote)
        if len(citations) >= limit:
            break
    return citations


def answer_from_citations(citations, notice: str, mode: str):
    if citations:
        answer = "Relevant passages from the available references:\n\n" + "\n\n".join(
            f"{item['document_id']} (page {item['page']}): {item['quoted_text']}"
            for item in citations
        )
    else:
        answer = "No matching passages were found in the references available to your role."
    return {
        "answer": answer,
        "citations": citations,
        "abstained": not bool(citations),
        "citation_valid": True,
        "retrieved_documents": [],
        "mode": mode,
        "notice": notice,
    }


def local_answer(question: str, role: str):
    citations = search_excerpts(question, role)
    return answer_from_citations(
        citations, "Gemini is unavailable. Showing matching source passages from local documents.",
        "local_excerpts",
    )
