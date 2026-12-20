# KnowledgeHub · Claims Assessment

KnowledgeHub is an educational motor-insurance claims workspace. It combines structured claim records, policy and procedure documents, deterministic checks and a supervised AI workflow to prepare a preliminary assessment for a human reviewer.

## 1. Project overview

### Problem
Claims officers need to reconcile policy dates, coverage wording, evidence requirements and repair estimates across several sources. Manual review can be slow and difficult to trace.

### Objectives
- Surface the relevant claim facts and policy references in one workspace.
- Calculate repeatable training estimates and apply explicit coverage rules.
- Coordinate policy and evidence specialists with a review checkpoint.
- Provide source-grounded chat and record reviewer decisions.

### Scope and use cases
Officers use the claims workspace and knowledge chat to prepare and submit drafts. Reviewers use the review queue and workflow tracking to record and inspect decisions. Both roles have their own overview. All records and policy wording are synthetic. The system does not settle claims or authorise repairs.

## 2. System architecture

![System architecture](ARCHITECTURE.svg)

```mermaid
flowchart LR
  U[Officer / reviewer] --> UI[HTML/CSS/JavaScript workspace]
  UI --> A[Local session or trusted identity gateway]
  A --> API[FastAPI routes]
  API --> W[LangGraph assessment]
  API --> R[RAG service]
  W --> T[Python business tools]
  T --> J[(Structured JSON)]
  W --> S[Policy and evidence specialists]
  S --> R
  R --> F[Role-filtered retrieval]
  F --> C[(Chroma vector database)]
  F --> B[BM25 lexical retriever]
  C -->|authorised chunks| B
  R --> M[Gemini chat and embedding models]
  W --> M
  W --> H[Human review interrupt]
  H --> D[(SQLite checkpoints and review records)]
  API --> D
```

| Component | Responsibility | Technology and reason |
|---|---|---|
| Workspace | Claim lookup, review queue, chat and tracking | Native HTML, CSS and JavaScript provide responsive forms and interactive views served by FastAPI. |
| API | Typed HTTP routes and role checks | FastAPI exposes an OpenAPI interface with Pydantic validation. |
| Business tools | Policy-date checks, training rules and estimates | Python keeps calculations reproducible and inspectable. |
| Orchestration | Coordinate specialists and pause for review | LangGraph provides explicit state, interrupts and checkpoints. |
| Model integration | Structured specialist findings and grounded answers | LangChain connects Gemini to typed prompts and retrievers. |
| Embeddings and index | Semantic search over document chunks | Gemini embeddings and persistent Chroma support similarity search. |
| Lexical retrieval | Match exact terminology and identifiers | BM25 complements semantic search. |
| Persistence | Review records, decisions and graph checkpoints | SQLite provides local durable storage with minimal setup. |

## 3. Data ingestion and processing

![Document ingestion](docs/INGESTION.svg)

```mermaid
flowchart LR
  P[Registered PDFs] --> E[pypdf page extraction]
  E --> D[Documents with source metadata]
  D --> S[Recursive character splitting]
  S --> I[Stable SHA-256 chunk IDs]
  I --> G[Gemini embeddings]
  G --> C[(Persistent Chroma)]
```

The loader reads `data/metadata/document_metadata.json` and extracts each registered PDF page. One-based page numbers and access levels travel with each chunk. The splitter defaults to 900 characters with 150 characters of overlap. Stable IDs allow repeated ingestion to upsert existing chunks. A reset deletes the configured collection before rebuilding it. Image-only PDFs need OCR beforehand.

The canonical corpus is under `data/knowledge_base`. Paired text files are inspection mirrors. The separately supplied archive is preserved under `data/source_pack` for comparison. Its document wording differs from the canonical corpus, so it is not silently mixed into the index. Structured claims are identical in both packs. Review and reconcile other source-pack records before replacing canonical files.

## 4. Embeddings and vector storage

The embedding adapter sends chunk text to the configured Gemini embedding model. Chroma stores vectors and metadata in `data/chroma`. Query embeddings use the same model. Cosine similarity ranks semantically related chunks. Changing the embedding model requires rebuilding the collection. Model calls may incur usage charges and send text to the provider.

## 5. Retrieval and grounded generation

![Grounded retrieval](docs/RETRIEVAL.svg)

```mermaid
flowchart TD
  Q[Question and optional recent chat] --> A[Resolve allowed access levels]
  A --> V[Chroma dense search]
  A --> B[BM25 over authorised chunks]
  V --> F[Weighted reciprocal rank fusion]
  B --> F
  F --> G[Gemini structured answer]
  G --> C[Check cited IDs and quotations]
  C -->|Verified| O[Answer and sources]
  C -->|Invalid| X[Abstain for review]
```

Hybrid retrieval is the default. Dense, threshold, MMR and BM25 strategies are available for evaluation. Optional multi-query retrieval generates alternate queries. The role filter runs before text reaches a model. The answer schema carries document IDs, page numbers and short quotes. Local checks verify that quoted text occurs in a retrieved chunk. This verifies quotations, not every inference in the answer. Unverified citations cause an abstention. Historical claims are examples and carry no policy authority.

Chat history is bounded, process-local and keyed by user, role and session. Only recent turns are used to resolve follow-ups. History disappears when the API restarts and is not shared across workers.

When vector search fails or returns no results, chat can search the registered local PDFs using role-filtered BM25. If Gemini generation is available, it can answer using those retrieved passages. If generation is unavailable, the workspace displays matching quotations with page citations and explains the reduced mode. Restore Gemini access for the full retrieval and generation workflow.

## 6. Multi-agent assessment

![Assessment workflow](AGENT_WORKFLOW.svg)

```mermaid
flowchart TD
  A[Load claim] --> B[Coverage and estimate tools]
  B --> S[Supervisor]
  S --> P[Policy specialist]
  S --> E[Evidence specialist]
  P --> C[Coordinator]
  E --> C
  C --> H[Pause for human review]
  H --> R[Reviewer decision resumes graph]
```

The supervisor uses a typed model response to describe routing. Both specialists are required by the graph even if the model selects only one. If the model is unavailable, routing falls back to both. The policy specialist interprets retrieved policy excerpts alongside rule results. The evidence specialist computes required, present and missing items from the training data, then explains procedure excerpts. Specialist failures produce a needs-review finding. The coordinator recommends human review or a request for more information. SQLite checkpoints preserve the paused graph state.

The officer first generates a draft, then explicitly sends it to the reviewer queue. A reviewer can approve the preliminary assessment, override it with a reason, or request information. Review events are saved in SQLite. Tracking shows saved outputs and decisions; it is not a timestamped execution trace of every agent. The streaming endpoint emits safe step names and interrupt events.

The Claims workspace starts with a claim ID search, followed by the Claim mailbox. Click a card to open an unassessed claim or continue an unsubmitted draft. A draft can also be opened by its claim ID. Once a claim is submitted, it leaves the mailbox and cannot be assessed again. Submitted and decided claims cannot be assessed again or changed through the review endpoint. Workflow tracking displays the recorded reviewer outcome alongside the original coverage rule result. Approval applies to the preliminary assessment and does not rewrite the underlying rule result or settle the claim.

For local demonstrations, a reviewer can use **Reset workflow database** in the sidebar clears saved assessments, review decisions and graph checkpoints after you type `RESET`. This cannot be undone. It preserves the source claim files and the Chroma index. The reset endpoint is disabled outside local, development and test modes, and refuses to reset while an assessment or decision is in progress.

## 7. Business rules and estimates

Coverage checks use the incident date, cancellation date, policy type and damage category. The named training rules live in `data/reference_data/coverage_rules.json`. The implementation applies those rules in a fixed order. Ambiguous cases require review. The estimate combines parts, labour hours and rate, a severity multiplier and tax from the rate card. It is indicative only and does not calculate a settlement.

## 8. Data and project layout

| Path | Contents |
|---|---|
| `src/knowledgehub/web` | Primary HTML, CSS and JavaScript workspace |
| `src/knowledgehub/api` | HTTP routes and request validation |
| `src/knowledgehub/agents` | Graph, specialist chains and safe progress events |
| `src/knowledgehub/ingestion` | PDF loading and chunking |
| `src/knowledgehub/retrieval` | Embeddings, vector store, retrievers and RAG |
| `src/knowledgehub/tools` | Deterministic rules and LangChain adapters |
| `src/knowledgehub/infrastructure` | SQLite reviews, checkpoints and chat memory |
| `src/knowledgehub/evaluation` | Golden-set runners and metrics |
| `data/reference_data` | Claims, schedules, rules, evidence and rates |
| `data/evaluation` | Retrieval, generation, tool and agent scenarios |
| `docs` | Presentation guide, diagrams and source map |

## 9. Run locally

On Windows, double-click `Start-KnowledgeHub.cmd` to start the workspace and open its address in your browser. If port 8000 is already in use, the launcher chooses the next available port. Keep the console open and use the address it prints.

Launch it from Windows when using Gemini. A restricted development environment may block outbound connections. To check generation, structured output and embeddings from your own PowerShell, run:

```powershell
.\.venv\Scripts\python.exe scripts/check_gemini.py
```

The check sends only invented examples to Gemini and may count toward API usage. It does not send project documents.

Use Python 3.11 or newer. From the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in the private `.env` file. Check that the configured chat and embedding model names are available to your account. Never commit the key. Then run:

```powershell
.\.venv\Scripts\python.exe -m knowledgehub.cli validate-data
.\.venv\Scripts\python.exe -m knowledgehub.cli ingest
.\.venv\Scripts\python.exe -m uvicorn knowledgehub.api.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/ in your browser. FastAPI serves the HTML, CSS and JavaScript workspace and its API from the same address. No second frontend process is needed. The API documentation is at http://127.0.0.1:8000/docs. Use CLM-1004 for a standard demonstration and CLM-1003 for missing evidence. Sign in on the shared login page using one of these local demonstration accounts.

| Role | Username | Password | Workspace pages |
|---|---|---|---|
| Claims Officer | `officer` | `Officer123!` | Overview, Claims workspace, Knowledge chat |
| Claims Reviewer | `reviewer` | `Reviewer123!` | Overview, Review queue, Workflow tracking |

Use **Sign out** to switch accounts. To test the full flow, sign in as the officer, submit a draft for review, sign out, and sign in as the reviewer. If the old server is already running, stop it with Ctrl+C and start it again to load the new interface.

## 10. API and security

| Route | Purpose |
|---|---|
| `POST /auth/login` | Start a local demo session with a username and password |
| `POST /auth/logout` | Revoke the local session |
| `GET /workspace/context` | Current role and workspace information |
| `GET /health` | Service health |
| `GET /claims/available` | Unassessed claims for the officer mailbox |
| `GET /claims/drafts` | Officer drafts awaiting submission |
| `GET /claims/{claim_id}/draft` | Reopen an unsubmitted draft |
| `GET /claims/{claim_id}` | Claim details |
| `POST /claims/{claim_id}/assessment` | Generate and save a draft |
| `POST /claims/{claim_id}/assessment/{request_id}/send-for-review` | Submit draft |
| `POST /claims/{claim_id}/assessment/stream` | Stream workflow progress |
| `GET /reviews/pending` | Reviewer queue |
| `POST /reviews/{request_id}/decision` | Resume review and record decision |
| `GET /workflow/tracking` | Saved reports and decisions |
| `POST /workspace/reset` | Clear local workflow records and checkpoints after confirmation |
| `POST /chat` and `POST /chat/clear` | Grounded chat and session clearing |

Local mode uses the sample accounts above and an eight-hour server-side session with an HttpOnly, SameSite=Strict cookie. The API ignores identity headers in local mode and checks the session role for each protected operation. Sessions are held in memory and end when the server restarts. The reviewer can reset the local workflow after confirming.

The sample passwords are public and are intended only for local demonstrations. Do not expose local mode to untrusted networks. Production deployment needs a trusted authentication gateway that strips client-supplied identity headers and injects verified values. Set `CLAIMS_ENV=production` and restrict direct access to the API behind the gateway. The gateway must forward authenticated identity for both workspace and API requests. Local demo login is disabled in production. Add record-level authorisation and production identity management before using sensitive real data.

## 11. Evaluation and verification

Run local checks without a Gemini key using `python -m unittest discover -s tests -v` after installing the project.

```powershell
.\.venv\Scripts\python.exe -m knowledgehub.cli evaluate-tools
.\.venv\Scripts\python.exe -m knowledgehub.cli evaluate-retrieval
.\.venv\Scripts\python.exe -m knowledgehub.cli evaluate-generation
.\.venv\Scripts\python.exe -m knowledgehub.cli evaluate-agents
```

Retrieval evaluation reports precision, recall, hit rate, MRR, nDCG and average precision. Generation evaluation checks citation IDs and abstention. Agent evaluation checks route and required tool calls. Retrieval requires the index and embedding access; generation and agents also require the chat model. `evaluate-retrieval --include-llm` adds query expansion. Optional RAGAS evaluation requires `pip install -e ".[evaluation]"` and incurs model calls.

## 12. Presentation and troubleshooting

The [technology decisions guide](docs/TECH_CHOICES.md) explains the trade-offs and alternatives for each major component.

Open [the interactive guide](docs/guide.html) for selectable workflow diagrams and interview prompts. The [PDF guide](docs/KnowledgeHub_Guide.pdf) provides a printable walkthrough. The [source map](docs/SOURCE_MAP.md) links definitions to line ranges and the [line guide](docs/SOURCE_LINES.md) explains logical statements. [Review notes](docs/REVIEW_NOTES.md) record findings, fixes and remaining work.

Troubleshooting examples are illustrative unless marked as observed in the review notes. Check environment configuration when the API cannot reach Gemini, rebuild the index after changing embeddings, and verify source metadata when citations cannot be resolved.

## 13. Person-based workflows and case studies

| Person | Main functions |
|---|---|
| Claims officer | Look up claims, generate a preliminary assessment, inspect findings and submit a draft. |
| Claims reviewer | Inspect pending reports, record a decision and review the saved history. |
| Knowledge researcher | Ask role-scoped questions, inspect citations and clear chat history. |
| Developer or operator | Validate data, ingest documents, run evaluations and configure deployment. |

The officer can use knowledge chat and the reviewer can use workflow tracking. The researcher is a usage perspective, and the operator has no dedicated UI role. The [person-based guide](docs/PERSONAS_AND_CASE_STUDIES.md) maps workflows to actions and expected results. The [case study results](docs/CASE_STUDY_RESULTS.md) record eight offline scenarios.

```powershell
.\.venv\Scripts\python.exe scripts/run_case_studies.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
