# Project checkpoint

The workspace includes the HTML, CSS and JavaScript interface served by FastAPI, deterministic business tools, the LangGraph review workflow, retrieval adapters and presentation guides.

## Verified locally

- Dataset cross-references and all 10 deterministic tool cases passed.
- Seventeen automated tests passed, covering the HTML workspace, dataset tools, PDF ingestion, claim locking, the review lifecycle, role scopes and citation checks.
- Eight offline case studies passed. See [case study results](docs/CASE_STUDY_RESULTS.md).
- PDF extraction produced 23 pages and 31 chunks.
- Gemini adapter constructors were checked with a placeholder key.

## Before a live demonstration

Configure a private `GEMINI_API_KEY`, verify model availability and run ingestion. Then run retrieval, generation and agent evaluations. Live provider calls and production authentication remain unverified.

See [README](README.md) for commands and [review notes](docs/REVIEW_NOTES.md) for the full readiness review.
