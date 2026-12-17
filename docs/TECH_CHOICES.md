# Technology decisions

Use this guide to explain the choices and their trade-offs during a presentation.

| Component | Why it fits this project | Alternative and trade-off |
|---|---|---|
| HTML, CSS and JavaScript | Responsive layouts, forms, chat and navigation run directly in the browser. FastAPI serves the assets without a separate build step. | React can help manage larger interfaces, with an additional build toolchain. |
| FastAPI | Typed routes and automatic API documentation make the service easy to inspect. | Flask is flexible and lightweight, with more manual validation and schema work. |
| Pydantic | Validates external records and structured model responses against explicit contracts. | Plain dataclasses are useful for internal objects, with less built-in input validation. |
| Python rules | Fixed coverage and cost calculations are repeatable and testable. | Model-only calculations can vary and are harder to audit. Real policy rules need domain approval. |
| pypdf | Extracts text and page provenance from the supplied digital PDFs. | OCR is needed for scans. Layout-aware extraction may help complex tables. |
| Recursive splitting | Overlap preserves context around chunk boundaries while limiting excerpt size. | Section-aware splitting can preserve document structure better when reliable headings exist. |
| SHA-256 chunk IDs | Content and location produce stable IDs for repeatable upserts. | Random IDs are simpler but can create duplicates on re-ingestion. Removed or changed chunks still require cleanup. |
| Gemini embeddings | Encodes semantic similarity for document and query search. | Local embedding models offer more control over data handling, with additional hosting and tuning. |
| Chroma | Persists vectors and metadata locally and supports filtered similarity search. | PostgreSQL with pgvector can suit shared deployments. FAISS offers vector indexing with more application-managed metadata. |
| BM25 | Rewards exact terms and identifiers that semantic search can miss. | Dense search helps with paraphrases. The hybrid approach combines both signals. |
| Reciprocal rank fusion | Combines ranked lists without assuming their raw scores share a scale. | Score fusion can use score magnitude when scores are calibrated. Tune weights against the golden set. |
| LangChain | Composes prompts, structured outputs, tool adapters and retrievers. | Direct SDK calls reduce framework dependencies and give more control over integration code. |
| LangGraph | Makes state transitions and human interrupt/resume explicit. | A custom state machine can be smaller, with persistence and recovery implemented by the application. |
| Gemini chat | Interprets retrieved text and returns typed specialist findings. | Other model providers or local models may fit different cost, privacy and latency constraints. Evaluate them against the same cases. |
| SQLite | Stores local review events and checkpoints with minimal setup. | PostgreSQL provides stronger shared-service concurrency and operational tooling. |
| RAG | Supplies current indexed references at answer time and supports source citations. | Fine-tuning can shape behaviour, but does not replace a maintained source corpus for traceable policy answers. |
| Role filtering | Limits retrieval to documents permitted for the supplied role. | Production identity and record-level authorisation still require a trusted gateway and application controls. |
| Golden sets | Provide repeatable retrieval, generation, tool and routing checks. | Manual review remains necessary for domain correctness and edge cases. |

## Walk through one request

1. The UI sends a claim ID to the API with the trusted role.
2. The graph loads the claim and invokes deterministic coverage and estimate tools.
3. The supervisor dispatches both specialists. Each receives relevant authorised excerpts.
4. The coordinator records a preliminary next action and the graph pauses.
5. The officer submits the saved draft. The reviewer resumes the graph and records a decision.

## Walk through one question

1. Resolve the role's allowed document levels.
2. Search Chroma and the authorised BM25 corpus.
3. Fuse rankings and send excerpts to the chat model.
4. Check cited IDs, pages and quotations against retrieved chunks.
5. Return the answer with sources or withhold it when citation verification fails.

The quotation check establishes that a quote exists in a retrieved chunk. A domain reviewer must still assess whether the answer follows from the source.
