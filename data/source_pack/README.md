# KnowledgeHub Synthetic Data Pack

This pack supplies the source material and structured records needed for the nine-day KnowledgeHub RAG + Agents project.

## Contents

- `rag_documents/policies/`: 6 policy PDFs and matching TXT files.
- `rag_documents/sops/`: 5 SOP PDFs and matching TXT files.
- `rag_documents/historical_claims/`: 8 historical case PDFs and matching TXT files.
- `structured_data/claims.json`: 10 synthetic claim records.
- `structured_data/policies.json`: matching synthetic policy schedule records.
- `structured_data/rate_card.json`: deterministic repair estimate rates.
- `structured_data/coverage_rules.json`: sample deterministic coverage decision rules.
- `evaluation/rag_golden_questions.json`: 20 RAG evaluation questions with expected sources/facts.
- `evaluation/tool_test_cases.json`: tool test cases.
- `agent_scenarios/claim_workflow_scenarios.json`: 8 end-to-end agent routing scenarios.
- `metadata/dataset_manifest.json`: source group metadata.

## How to use it

1. Copy `rag_documents/` into the KnowledgeHub `data/raw/` folder.
2. Copy `structured_data/` into `data/synthetic_db/`.
3. Keep `evaluation/` and `agent_scenarios/` in the repository for regression tests.
4. Load the PDF files using the selected document loader. TXT files are included as a fallback and for easy manual inspection.
5. Use `document_id` in each file's metadata block as the stable source identifier. Preserve it on every chunk.
6. Use `claims.json`, `policies.json`, `rate_card.json` and `coverage_rules.json` for deterministic Python tools; do not ask the LLM to invent these values.

## Important scenario notes

- `CLM-1004` is the main demo claim: active comprehensive schedule, front-bumper damage, some evidence present, review still required.
- `CLM-1005` has an incident outside the policy period.
- `CLM-1003` is missing close-up photographs.
- `CLM-1002` has own-vehicle damage under a third-party-only policy.
- `CLM-1007` has a cancellation date before the incident.
- `CLM-1008` is a theft case missing key documents.
- `CLM-1009` describes standalone engine failure without an accidental event.
- `CLM-1010` is a fire case with incomplete supporting evidence.

The policy tool should return `needs_review` when evidence is incomplete or a case is ambiguous. Never automatically approve, reject or settle a claim. The human-review stage is mandatory.

## Synthetic data notice

All names, identifiers, policies, rules, events and amounts are fictional. This is an educational prototype dataset, not legal advice, insurance wording for sale, an insurer's operating procedure or a real claims dataset.
