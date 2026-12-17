# People, features and case studies

KnowledgeHub supports two application roles. Researchers use the same role-scoped chat and tracking screens. Developers and operators manage the application outside the UI.

## Claims officer

**Goal** Prepare a traceable preliminary assessment.

| Feature | What the officer does | What happens |
|---|---|---|
| Overview | Open the officer workspace | The UI shows available workspaces and their purposes. |
| Claim lookup | Enter a claim ID | FastAPI returns the structured claim, policy number, incident and damage details. |
| Assessment | Run the assessment | Python checks policy dates and coverage, calculates an indicative estimate and compares evidence requirements. LangGraph coordinates the specialists. |
| Findings | Expand coverage, evidence, estimate and specialist sections | The officer sees the recommendation, missing items and supporting findings. A model failure can leave specialist findings marked for review. |
| Handoff | Send the saved draft for review | The request enters the reviewer queue. Generating a draft alone does not submit it. |
| Research | Open RAG Chat and ask a policy question | Role-filtered retrieval supplies excerpts. The answer includes checked quotations or an abstention. |
| Tracking | Open Workflow Tracking | The officer can inspect saved reports and decision history for all records exposed by the current prototype. |

## Claims reviewer

**Goal** Inspect the evidence and record a human decision.

| Feature | What the reviewer does | What happens |
|---|---|---|
| Pending queue | Open the reviewer workspace and select a request | The API returns submitted assessments to the reviewer role. |
| Inspection | Read the rationale, evidence and specialist findings | The reviewer can compare deterministic results with the model's interpretation. |
| Decision | Approve the preliminary assessment, override it with a reason, or request more information | The paused graph resumes and SQLite records the decision. A decision is not a claim settlement. |
| Tracking | Inspect the saved report and event history | The report status and recorded decision appear in the tracking view. |
| Research | Ask a source question | Reviewer retrieval includes shared, officer and reviewer document levels. |

## Knowledge researcher

This is a usage perspective for either role. Ask a policy or procedure question, open the source quotations, and ask a follow-up. Recent chat messages help resolve references. They are not evidence. Clear chat to start a new session. History is bounded and held in API memory. The officer can access shared and officer material. Unknown roles are rejected.

## Developer and operator

These are maintenance responsibilities. The application has no administrator workspace.

| Responsibility | Entry point |
|---|---|
| Validate structured records and references | python -m knowledgehub.cli validate-data |
| Extract, split, embed and index registered PDFs | python -m knowledgehub.cli ingest |
| Evaluate deterministic tools | python -m knowledgehub.cli evaluate-tools |
| Compare retrieval strategies | python -m knowledgehub.cli evaluate-retrieval |
| Evaluate generated answers and agents | python -m knowledgehub.cli evaluate-generation and evaluate-agents |
| Inspect API routes and service health | /docs and /health on the local FastAPI service |
| Check local behaviour | python -m unittest discover -s tests -v |

Ingestion and model-backed evaluations require a private Gemini key and can incur usage charges. The operator must configure trusted identity headers and restrict direct access in deployment. Local role switching is for demonstrations.

## Demonstration case studies

For each case, load the claim in the officer workspace, run the assessment, inspect the relevant finding and send the draft to the reviewer. Reviewers can record a decision and inspect tracking. The expected outcomes below are training recommendations.

| Case | What to showcase | Expected result |
|---|---|---|
| CLM-1004 · Collision | Check the active policy, estimate and evidence checklist. Submit the draft and open the reviewer queue. | needs_review, human_review |
| CLM-1003 · Photographs | Expand the evidence checklist and inspect missing photographs. | needs_review, request_more_information |
| CLM-1005 · Policy period | Compare the incident date with the policy period. | not_covered, human_review |
| CLM-1002 · Third-party-only | Inspect the own-vehicle damage rule for a third-party-only policy. | not_covered, human_review |
| CLM-1008 · Theft | Inspect missing police-report and keys information. | needs_review, request_more_information |
| CLM-1007 · Cancellation | Inspect the cancellation date rule. | not_covered, human_review |
| CLM-1009 · Mechanical failure | Inspect the standalone mechanical-breakdown rule. | not_covered, human_review |
| CLM-1010 · Fire | Inspect missing authority report and inspection findings. | needs_review, request_more_information |

### Reproduce the checks

From the project root in PowerShell

    .\.venv\Scripts\python.exe scripts/run_case_studies.py
    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

The case runner disables the model key, uses a temporary SQLite database and checks coverage, routing, specialist fallback and the review interrupt for all eight cases. It also submits, resumes and records a decision for CLM-1004. Results are written to [Case study results](CASE_STUDY_RESULTS.md). The unit tests cover role scopes, quote verification using a stub model, ingestion, navigation and review handoff.

### Live demonstration checks

1. Configure the private key and run ingestion as described in the README.
2. Start FastAPI and open http://127.0.0.1:8000/. Ask a question about POL-001 and inspect its document ID, page and quote.
3. Compare officer and reviewer retrieval using local role selection. Reviewer-only source text must not appear for an officer.
4. Run the collision and missing-photograph cases. Inspect specialist findings and citations, submit the drafts and record reviewer decisions.
5. Run the retrieval, generation and agent evaluations. Review the results for failures and unsupported answers.

Live provider quality and access through a production gateway require separate verification. The offline checks cannot establish either.
