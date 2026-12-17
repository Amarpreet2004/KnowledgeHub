# Python source map

Line ranges refer to the current source tree. Each entry identifies a definition
and its first docstring sentence. Module-level statements are listed separately.

## [src/knowledgehub/__init__.py](../src/knowledgehub/__init__.py)

- Empty package marker.

## [src/knowledgehub/agents/__init__.py](../src/knowledgehub/agents/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/agents/specialists.py](../src/knowledgehub/agents/specialists.py)

- Lines 9–50, `build_policy_specialist_chain` — Create a policy specialist as ChatPromptTemplate | structured Gemini.
- Lines 53–94, `build_evidence_specialist_chain` — Create an evidence specialist using a typed LangChain output schema.
- Lines 97–141, `_to_domain_finding`
- Lines 144–162, `run_policy_specialist`
- Lines 165–183, `run_evidence_specialist`
- Module-level statements start on lines 1, 2, 3, 4, 5, 6.

## [src/knowledgehub/agents/streaming.py](../src/knowledgehub/agents/streaming.py)

- Lines 9–62, `stream_assessment`
- Lines 32–56, `_stream`
- Module-level statements start on lines 1, 2, 4, 5, 6.

## [src/knowledgehub/agents/workflow.py](../src/knowledgehub/agents/workflow.py)

- Lines 24–41, `AssessmentState`
- Lines 44–48, `_is_transient_agent_error` — Recognise transport failures without retrying business/validation errors.
- Lines 51–59, `_assessment_route` — Deterministic safety routing; never converts a coverage result into settlement.
- Lines 62–297, `_build_assessment_nodes` — Create graph nodes with injectable LangChain tool dependencies.
- Lines 300–350, `build_assessment_graph` — Compile the multi-agent StateGraph with an optional persistent saver.
- Lines 353–367, `_unpack_graph_result` — Support both dictionary graph outputs and LangGraph GraphOutput wrappers.
- Lines 370–402, `run_assessment` — Run assessment until it pauses for the mandatory human-review interrupt.
- Lines 405–431, `resume_assessment` — Resume a paused graph using LangGraph Command(resume=...).
- Lines 65–73, `load_claim`
- Lines 75–106, `deterministic_assessment`
- Lines 108–149, `supervisor` — The supervisor chooses which specialist analyses are required.
- Lines 151–188, `policy_specialist`
- Lines 190–246, `evidence_specialist`
- Lines 248–261, `coordinator`
- Lines 263–287, `human_review`
- Lines 334–343, `route_to_specialists`
- Module-level statements start on lines 1, 8, 10, 11, 12, 14, 15, 16, 17, 18.

## [src/knowledgehub/api/__init__.py](../src/knowledgehub/api/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/api/main.py](../src/knowledgehub/api/main.py)

- Lines 36–37, `workspace_home`
- Lines 41–57, `workspace_context` — Describe the UI mode. Production identity must come from a trusted gateway.
- Lines 60–62, `ReviewerDecisionRequest`
- Lines 65–67, `ChatRequest`
- Lines 70–71, `ClearChatRequest`
- Lines 74–75, `ResetWorkspaceRequest`
- Lines 78–80, `require_officer`
- Lines 83–87, `checked_claim`
- Lines 90–94, `local_workspace_enabled`
- Lines 97–100, `require_role`
- Lines 104–105, `health`
- Lines 109–115, `available_claims`
- Lines 119–125, `officer_drafts`
- Lines 129–134, `officer_draft`
- Lines 138–152, `reset_workspace`
- Lines 156–182, `chat`
- Lines 186–193, `clear_chat`
- Lines 197–202, `claim_details`
- Lines 206–234, `assess_claim`
- Lines 238–250, `send_assessment_for_review`
- Lines 254–276, `stream_claim_assessment`
- Lines 280–284, `pending_review_requests`
- Lines 288–291, `workflow_tracking` — List generated assessments and reviewer decisions for tracking.
- Lines 295–333, `record_review_decision`
- Lines 264–274, `event_stream`
- Lines 266–267, `save`
- Module-level statements start on lines 1, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 25, 30, 31, 32.

## [src/knowledgehub/api/schemas.py](../src/knowledgehub/api/schemas.py)

- Lines 5–6, `AssessmentRequest`
- Module-level statements start on lines 1, 2.

## [src/knowledgehub/cli.py](../src/knowledgehub/cli.py)

- Lines 14–49, `main`
- Module-level statements start on lines 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 52.

## [src/knowledgehub/config/__init__.py](../src/knowledgehub/config/__init__.py)

- Empty package marker.

## [src/knowledgehub/config/logging_config.py](../src/knowledgehub/config/logging_config.py)

- Lines 6–14, `SensitiveDataFilter`
- Lines 17–29, `configure_logging`
- Lines 32–33, `get_logger`
- Lines 9–14, `filter`
- Module-level statements start on lines 1, 2, 3.

## [src/knowledgehub/config/settings.py](../src/knowledgehub/config/settings.py)

- Lines 15–44, `Settings`
- Lines 48–49, `get_settings`
- Module-level statements start on lines 1, 6, 7, 8, 9, 10, 12.

## [src/knowledgehub/core/__init__.py](../src/knowledgehub/core/__init__.py)

- Empty package marker.

## [src/knowledgehub/core/constants.py](../src/knowledgehub/core/constants.py)

- Module-level statements start on lines 1, 2, 3, 4, 5, 6, 7, 8.

## [src/knowledgehub/core/exceptions.py](../src/knowledgehub/core/exceptions.py)

- Lines 2–10, `KnowledgeHubError`
- Lines 13–13, `ConfigurationError`
- Lines 14–14, `ValidationError`
- Lines 15–15, `PermissionDeniedError`
- Lines 16–16, `ExternalServiceError`
- Lines 17–17, `WorkflowError`
- Lines 20–26, `ResourceNotFoundError`
- Lines 3–7, `__init__`
- Lines 9–10, `to_dict`
- Lines 21–26, `__init__`
- Module-level statements start on lines 1.

## [src/knowledgehub/domain/__init__.py](../src/knowledgehub/domain/__init__.py)

- Empty package marker.

## [src/knowledgehub/domain/data_contracts.py](../src/knowledgehub/domain/data_contracts.py)

- Lines 11–19, `ClaimsDataset`
- Lines 22–30, `PoliciesDataset`
- Lines 33–37, `CoverageRule`
- Lines 40–50, `CoverageRulesDataset`
- Lines 53–55, `DamageRate`
- Lines 58–66, `RepairRateCard`
- Lines 69–74, `EvidenceRequirement`
- Lines 77–79, `EvidenceRequirementsDataset`
- Lines 82–87, `RetrievalGoldenCase`
- Lines 90–97, `GenerationGoldenCase`
- Lines 100–105, `ToolTestCase`
- Lines 108–114, `AgentScenario`
- Lines 117–118, `DocumentMetadataDataset`
- Lines 15–19, `unique_claim_ids`
- Lines 26–30, `unique_policy_numbers`
- Lines 46–50, `unique_rule_ids`
- Module-level statements start on lines 1, 6, 7, 8.

## [src/knowledgehub/domain/models.py](../src/knowledgehub/domain/models.py)

- Lines 13–15, `DomainModel` — Shared strict validation settings for domain objects.
- Lines 18–44, `DocumentMetadata`
- Lines 47–59, `ClaimRecord`
- Lines 62–77, `PolicySchedule`
- Lines 80–87, `Citation`
- Lines 90–94, `RetrievedChunk`
- Lines 97–103, `CoverageDecision`
- Lines 106–117, `RepairEstimate`
- Lines 120–124, `EvidenceFinding`
- Lines 127–132, `SpecialistFinding`
- Lines 135–145, `PreliminaryAssessment`
- Lines 148–157, `SupervisorDecision` — Typed routing instruction returned by the LangChain supervisor chain.
- Lines 160–169, `ReviewerDecision` — Human reviewer input for the LangGraph interrupt/resume boundary.
- Lines 32–44, `validate_source_dates` — Validate dates only where the source type requires them.
- Lines 74–77, `validate_policy_dates`
- Lines 154–157, `require_unique_specialists`
- Lines 166–169, `require_override_reason`
- Module-level statements start on lines 1, 7, 8, 10.

## [src/knowledgehub/evaluation/__init__.py](../src/knowledgehub/evaluation/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/evaluation/agent_runner.py](../src/knowledgehub/evaluation/agent_runner.py)

- Lines 8–34, `run_agent_evaluation`
- Module-level statements start on lines 1, 2, 3, 4, 5.

## [src/knowledgehub/evaluation/generation_runner.py](../src/knowledgehub/evaluation/generation_runner.py)

- Lines 9–49, `run_generation_evaluation`
- Module-level statements start on lines 1, 2, 4, 5, 6.

## [src/knowledgehub/evaluation/metrics.py](../src/knowledgehub/evaluation/metrics.py)

- Lines 5–12, `precision_at_k`
- Lines 15–21, `recall_at_k`
- Lines 24–25, `hit_rate_at_k`
- Lines 28–33, `reciprocal_rank`
- Lines 36–47, `ndcg_at_k`
- Lines 50–60, `average_precision`
- Lines 63–101, `evaluate_retrieval` — Compute ranking metrics; unanswerable questions are scored separately.
- Lines 104–105, `citation_validity`
- Lines 108–109, `abstention_correct`
- Lines 86–87, `mean`
- Module-level statements start on lines 1, 2.

## [src/knowledgehub/evaluation/ragas_runner.py](../src/knowledgehub/evaluation/ragas_runner.py)

- Lines 5–44, `run_ragas_evaluation` — Run Faithfulness, Answer Relevancy, Context Precision and Context Recall.
- Lines 47–74, `run_ragas_golden_set_evaluation` — Prepare answerable generation golden cases and evaluate them with RAGAS.
- Module-level statements start on lines 1, 2.

## [src/knowledgehub/evaluation/retrieval_runner.py](../src/knowledgehub/evaluation/retrieval_runner.py)

- Lines 9–18, `_unique_document_ids` — Collapse chunk-level results to unique source document IDs, preserving rank.
- Lines 21–59, `run_retrieval_evaluation` — Compare dense, MMR, hybrid, and optionally query-expanded retrieval.
- Module-level statements start on lines 1, 2, 4, 5, 6.

## [src/knowledgehub/evaluation/tool_runner.py](../src/knowledgehub/evaluation/tool_runner.py)

- Lines 8–37, `run_tool_evaluation`
- Module-level statements start on lines 1, 2, 3, 4, 5.

## [src/knowledgehub/infrastructure/__init__.py](../src/knowledgehub/infrastructure/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/infrastructure/chat_memory.py](../src/knowledgehub/infrastructure/chat_memory.py)

- Lines 6–42, `InMemoryChatHistory` — Keep recent user/assistant turns isolated by authenticated user and session.
- Lines 9–13, `__init__`
- Lines 15–21, `get`
- Lines 23–38, `add_exchange`
- Lines 40–42, `clear`
- Module-level statements start on lines 1, 2, 3, 45.

## [src/knowledgehub/infrastructure/checkpointing.py](../src/knowledgehub/infrastructure/checkpointing.py)

- Lines 9–28, `sqlite_checkpointer` — Yield a live SqliteSaver and keep its connection open for graph use.
- Module-level statements start on lines 1, 2, 3, 4, 5.

## [src/knowledgehub/infrastructure/sqlite_store.py](../src/knowledgehub/infrastructure/sqlite_store.py)

- Lines 10–265, `ReviewStore`
- Lines 11–14, `__init__`
- Lines 17–21, `_connect` — Commit or roll back each operation, then release the file handle.
- Lines 23–35, `_initialise`
- Lines 37–52, `claim_states` — Return saved or in-progress claims without exposing report contents.
- Lines 54–68, `reserve_assessment` — Atomically prevent duplicate assessments, including concurrent requests.
- Lines 70–73, `release_assessment`
- Lines 75–87, `get_draft`
- Lines 89–109, `begin_decision` — Claim a pending review before resuming its graph.
- Lines 111–114, `cancel_decision`
- Lines 116–127, `reset_workspace` — Clear local workflow history and checkpoints, keeping source data and vectors.
- Lines 129–151, `create_request`
- Lines 153–178, `submit_for_review` — Move a generated assessment into the reviewer queue exactly once.
- Lines 180–201, `list_pending_requests` — Return outstanding reviewer requests, including their saved assessment.
- Lines 203–236, `list_workflow_tracking` — Return generated assessments and their review-event history.
- Lines 238–265, `record_decision`
- Module-level statements start on lines 1, 2, 3, 4, 5, 6, 7.

## [src/knowledgehub/ingestion/__init__.py](../src/knowledgehub/ingestion/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/ingestion/chunking.py](../src/knowledgehub/ingestion/chunking.py)

- Lines 8–48, `chunk_documents` — Split page Documents and assign stable, traceable chunk identifiers.
- Module-level statements start on lines 1, 2, 4, 5.

## [src/knowledgehub/ingestion/document_loader.py](../src/knowledgehub/ingestion/document_loader.py)

- Lines 14–57, `load_pdf_documents` — Extract each registered PDF into one LangChain Document per page.
- Module-level statements start on lines 1, 7, 9, 10, 11.

## [src/knowledgehub/ingestion/pipeline.py](../src/knowledgehub/ingestion/pipeline.py)

- Lines 8–16, `run_ingestion`
- Module-level statements start on lines 1, 2, 3, 4, 5.

## [src/knowledgehub/retrieval/__init__.py](../src/knowledgehub/retrieval/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/retrieval/bm25.py](../src/knowledgehub/retrieval/bm25.py)

- Lines 5–21, `build_bm25_retriever` — Create a framework-native BM25 retriever from authorized Documents.
- Module-level statements start on lines 1, 2.

## [src/knowledgehub/retrieval/dense.py](../src/knowledgehub/retrieval/dense.py)

- Lines 4–35, `build_dense_retriever` — Build a role-filtered dense retriever (or its MMR/threshold variant).
- Module-level statements start on lines 1.

## [src/knowledgehub/retrieval/gemini_client.py](../src/knowledgehub/retrieval/gemini_client.py)

- Lines 6–31, `get_chat_model`
- Lines 34–59, `with_gemini_retry` — Apply LangChain Runnable retry semantics only to transient Gemini errors.
- Module-level statements start on lines 1, 2, 3.

## [src/knowledgehub/retrieval/hybrid.py](../src/knowledgehub/retrieval/hybrid.py)

- Lines 6–25, `build_ensemble_retriever` — Combine retrievers with LangChain's weighted Reciprocal Rank Fusion.
- Lines 28–45, `build_hybrid_retriever` — Combine role-filtered dense and BM25 retrievers with weighted RRF.
- Lines 48–61, `build_multi_query_retriever` — Use LangChain MultiQueryRetriever to generate alternate search queries.
- Module-level statements start on lines 1, 2, 3.

## [src/knowledgehub/retrieval/local_search.py](../src/knowledgehub/retrieval/local_search.py)

- Lines 19–21, `_tokens`
- Lines 25–26, `_local_chunks`
- Lines 29–40, `retrieve_local_documents` — Rank authorised local chunks for use when vector search is unavailable.
- Lines 43–46, `search_excerpts` — Rank only authorised local PDF chunks and return verbatim citations.
- Lines 49–96, `excerpt_citations` — Select passages directly from already-authorised source documents.
- Lines 99–115, `answer_from_citations`
- Lines 118–123, `local_answer`
- Module-level statements start on lines 1, 3, 4, 6, 7, 8, 10, 15.

## [src/knowledgehub/retrieval/rag.py](../src/knowledgehub/retrieval/rag.py)

- Lines 31–42, `format_documents` — Format LangChain Documents while retaining citation provenance.
- Lines 45–51, `_normalise_quote` — Ignore PDF line wrapping and typographic variants in quotations.
- Lines 54–68, `_verified_source`
- Lines 71–303, `RAGService` — Build retrievers and a structured-output RAG chain on demand.
- Lines 306–322, `_model_service_unavailable` — Recognise provider failures without swallowing access or application errors.
- Lines 325–342, `_service_notice` — Return a useful explanation without exposing provider messages or keys.
- Lines 74–75, `__init__`
- Lines 77–126, `build_retriever`
- Lines 128–130, `retrieve`
- Lines 132–155, `answer`
- Lines 157–303, `_answer`
- Module-level statements start on lines 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 15, 17.

## [src/knowledgehub/retrieval/schemas.py](../src/knowledgehub/retrieval/schemas.py)

- Lines 7–11, `AnswerCitation`
- Lines 14–18, `GroundedAnswer`
- Lines 21–25, `SpecialistCitation`
- Lines 28–35, `SpecialistOutput` — Minimal structured fields requested from Gemini; provenance is enriched locally.
- Module-level statements start on lines 1, 2, 4.

## [src/knowledgehub/retrieval/vector_store.py](../src/knowledgehub/retrieval/vector_store.py)

- Lines 6–102, `ChromaVectorStore` — Small application adapter around ``langchain_chroma.Chroma``.
- Lines 14–15, `__init__`
- Lines 17–38, `_dependencies`
- Lines 40–49, `open` — Open the configured persistent Chroma collection or an experiment collection.
- Lines 51–83, `ingest` — Upsert LangChain Documents using deterministic chunk IDs.
- Lines 85–102, `load_authorized_documents` — Return LangChain Documents for BM25 after applying access control.
- Module-level statements start on lines 1, 2, 3.

## [src/knowledgehub/security/__init__.py](../src/knowledgehub/security/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/security/access_control.py](../src/knowledgehub/security/access_control.py)

- Lines 10–13, `allowed_access_levels`
- Lines 16–17, `document_is_accessible`
- Lines 20–22, `filter_accessible_documents`
- Module-level statements start on lines 1, 2, 4.

## [src/knowledgehub/services/__init__.py](../src/knowledgehub/services/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/services/assessment_service.py](../src/knowledgehub/services/assessment_service.py)

- Lines 6–25, `AssessmentService`
- Lines 7–8, `__init__`
- Lines 10–25, `prepare_preliminary_assessment`
- Module-level statements start on lines 1, 2, 3.

## [src/knowledgehub/services/data_repository.py](../src/knowledgehub/services/data_repository.py)

- Lines 23–166, `DataRepository`
- Lines 170–171, `get_data_repository`
- Lines 24–28, `__init__`
- Lines 31–34, `_read`
- Lines 37–38, `_validate_list`
- Lines 40–43, `claims`
- Lines 45–48, `policies`
- Lines 50–65, `coverage_rules`
- Lines 67–70, `repair_rate_card`
- Lines 72–75, `evidence_requirements`
- Lines 77–83, `document_metadata`
- Lines 85–88, `retrieval_golden_set`
- Lines 90–93, `generation_golden_set`
- Lines 95–98, `tool_test_cases`
- Lines 100–103, `agent_scenarios`
- Lines 105–166, `validate_cross_references` — Validate JSON schemas, IDs, file paths and all cross-file references.
- Module-level statements start on lines 1, 2, 3, 4, 6, 8, 9, 20.

## [src/knowledgehub/tools/__init__.py](../src/knowledgehub/tools/__init__.py)

- Module-level statements start on lines 1.

## [src/knowledgehub/tools/claims_tools.py](../src/knowledgehub/tools/claims_tools.py)

- Lines 8–87, `ClaimsTools`
- Lines 9–10, `__init__`
- Lines 12–16, `get_claim_details`
- Lines 18–63, `lookup_policy_coverage`
- Lines 65–87, `calculate_repair_estimate`
- Module-level statements start on lines 1, 2, 3, 4, 5.

## [src/knowledgehub/tools/langchain_tools.py](../src/knowledgehub/tools/langchain_tools.py)

- Lines 6–56, `build_langchain_tools` — Build role-scoped LangChain tools with validated, narrow interfaces.
- Lines 20–22, `get_claim_details` — Retrieve one authoritative structured claim record by claim ID.
- Lines 25–31, `lookup_policy_coverage` — Apply deterministic training coverage rules to a policy and incident.
- Lines 34–40, `calculate_repair_estimate` — Calculate an indicative repair estimate from the approved training rate card.
- Lines 43–49, `search_knowledge` — Retrieve authorised policy and procedure excerpts with source metadata.
- Module-level statements start on lines 1, 2, 3.
