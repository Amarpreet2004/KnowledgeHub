# Code review and readiness

## Review scope

The Python source was read module by module, including the two original frontend files, and the configuration, dataset contracts and entry points were inspected. [SOURCE_MAP.md](SOURCE_MAP.md) provides definition-level line ranges. [SOURCE_LINES.md](SOURCE_LINES.md) describes logical statements. Both are generated from the Python syntax tree and serve as navigation aids.

## Findings and changes

| Area | Finding | Change |
|---|---|---|
| Frontend | The original screens had limited visual hierarchy. The alternate reviewer form disabled the override reason until a form submission. | Added an overview, workspace cards, status styling and evidence warnings. The reason field remains editable. |
| UI configuration | The separate Streamlit process did not read the project environment file. | Load the local environment file before resolving the API URL and deployment mode. Existing environment variables retain precedence. |
| Documentation | The architecture diagram used a generic storage label. | Name SQLite, JSON, Chroma and Gemini explicitly. Add role-based workflows and repeatable case studies. |
| RAG | A citation could resolve to a document even when its quote did not occur in the retrieved text. | Require a matching quote and withhold the answer when citation checks fail. |
| Specialist context | Retrieval could include unrelated source types or policies. | Policy context is restricted to the applicable document IDs. Evidence context is restricted to procedures and guidelines. |
| Ingestion | Page metadata included a list that could be rejected by vector-store versions. | Retained the scalar page number and removed the unused list. |
| Estimates | Scaled parts and labour were returned alongside a separate severity adjustment, making the breakdown easy to double count. | Return base parts and labour, the adjustment and tax separately. |
| SQLite | The connection context committed transactions without closing the file handle on Windows. | Close each connection after the transaction. |
| Naming | Some graph helpers and local variables were generic. | Renamed private graph helpers and local names for clarity. Public routes, JSON fields and tool names remain compatible. |
| Data | The additional pack has different document wording under the same IDs. | Preserve it in `data/source_pack` and keep the registered corpus authoritative. The four structured JSON datasets compare equal after parsing. |

## Checks performed

- Data validation passed with 10 claims, 10 policy schedules, 23 registered documents, 7 coverage rules, 9 rate-card scenarios, 5 evidence groups, 20 retrieval cases, 20 generation cases, 10 tool cases and 8 agent scenarios.
- All 10 deterministic tool cases passed.
- Six local automated tests passed for dataset/tools, PDF ingestion, Streamlit navigation, the API review lifecycle with the model unavailable, role scopes and citation checks with a stub model.
- All eight synthetic case studies passed coverage, routing, specialist fallback and review-interrupt checks. The collision case also passed the reviewer handoff.
- The PDF loader extracted 23 pages and the splitter produced 31 chunks.
- Gemini chat and embedding adapter constructors were checked with a placeholder key. No provider requests were made.

## Remaining work

1. Supply a private Gemini API key and verify the configured model IDs with the account. Run ingestion and live retrieval, generation and agent evaluations. These calls can incur charges and transmit synthetic document text to the provider.
2. Test the production identity gateway. The API trusts forwarded role headers, so direct network access must be restricted. Add record-level access controls to tracking and claim lookup before handling real data.
3. Validate coverage and evidence rules with a domain expert. Rule conditions are implemented in Python and changes to the JSON rule text do not automatically change the decision logic.
4. Add durable job and agent-event logging if detailed execution traces are required. Tracking currently shows saved results and review events.
5. Add concurrency controls for review submission and decisions, secure audit retention, backup and monitoring before multi-user deployment.
6. Review document privacy, provider terms and retention requirements. Process-local chat memory resets on restart and is not shared between workers.
7. Add OCR for scanned documents and an index migration procedure for changes to embedding models or corpus versions.

## Troubleshooting examples

The following are practice scenarios for a presentation. They are hypothetical unless listed in the findings above.

| Scenario | Investigation and resolution |
|---|---|
| A policy question returns no source | Check the role scope, registered metadata and index contents. Rebuild the index if the intended source is missing. |
| A provider request times out | Check connectivity, quota and configured timeout. Retry transient failures and route unresolved cases to review. |
| An answer cites the wrong page | Compare the citation with the retrieved chunk and page metadata. Reject the answer when the quote cannot be verified. |
| A new embedding model produces poor matches | Rebuild the collection using the same model for ingestion and queries, then compare retrieval metrics. |
| A reviewer cannot see a report | Check that the officer submitted the draft and that the reviewer is using the correct role and environment. |

## Module review

| Module | Responsibility and review point |
|---|---|
| `config` | Resolves paths and settings. Keep secrets in the private environment file. |
| `domain` | Defines validated records and output contracts. Update contracts alongside dataset changes. |
| `services/data_repository.py` | Loads JSON and checks references. Extend validation when adding new relationships. |
| `tools/claims_tools.py` | Applies ordered coverage rules and rate-card calculations. Review rule changes with a domain specialist. |
| `tools/langchain_tools.py` | Exposes narrow tool interfaces for the graph. Access scope follows the supplied role. |
| `ingestion` | Extracts registered PDF pages and assigns stable chunk IDs. Image-only pages need OCR. |
| `retrieval` | Builds dense, sparse and hybrid retrievers and verifies citation quotes. Model-backed operations require credentials. |
| `agents` | Coordinates specialists and pauses for review. Both specialists are required; model failures can produce manual-review findings. |
| `infrastructure` | Stores reviews and graph checkpoints in SQLite and bounds chat memory. Chat memory is process-local. |
| `security` | Maps known roles to document access levels. The gateway must establish identity. |
| `api` | Exposes role-checked routes. The streaming endpoint reports progress and does not itself submit a review request. |
| `frontend` | Provides the primary workspace and a compatibility launcher. Local role selection is for demonstrations. |
| `evaluation` | Runs golden-set checks and optional model judging. Live metrics need a configured provider and index. |
| `cli.py` | Provides validation, ingestion and evaluation commands. Resetting an index is destructive to that collection. |
