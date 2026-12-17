# KnowledgeHub architecture

![System architecture](ARCHITECTURE.svg)

FastAPI serves the HTML, CSS and JavaScript workspace from the same origin as the API. The workspace calls the API over HTTP. The API checks the role supplied by a trusted identity gateway. Assessment routes use Python tools and a LangGraph workflow. Chat and specialist analysis use the retrieval service.

## Assessment

![Assessment workflow](AGENT_WORKFLOW.svg)

The graph loads a claim, applies deterministic checks and dispatches the policy and evidence specialists. The coordinator prepares a preliminary recommendation and pauses at a human-review interrupt. The officer submits the saved draft to the reviewer queue. A reviewer decision resumes the checkpointed graph.

## Ingestion

![Ingestion](docs/INGESTION.svg)

Registered PDFs are extracted page by page, split into chunks and embedded. Chroma persists vectors with source metadata. TXT mirrors and the separate source pack are excluded from ingestion.

## Retrieval

![Retrieval](docs/RETRIEVAL.svg)

Role filtering limits the searchable corpus. Dense and BM25 results are combined through weighted reciprocal rank fusion. Gemini receives the retrieved excerpts. Local checks compare citations with the retrieved text.

## Storage and boundaries

Structured training records live in JSON. SQLite stores review requests, decisions and graph checkpoints. Chat memory is bounded and process-local. The application requires a trusted gateway for deployment and a private Gemini key for model-backed operations.

See [README](README.md) for setup and [review notes](docs/REVIEW_NOTES.md) for limitations.
The [person-based guide](docs/PERSONAS_AND_CASE_STUDIES.md) describes the officer, reviewer, researcher and operator workflows.
