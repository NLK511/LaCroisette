Implement the system incrementally using bottom‑up composable skills.  
Avoid monolithic agent logic.
 
 ## Current operating rules
 - Follow AGENTS.md strictly.  
 - Work from TASKS.yaml in dependency order.  
 - Do not skip unfinished dependencies.  
 - Keep each commit/task scoped and testable.
 
 ## Phases
 1. Foundation
 2. Brand and text primitives
 3. Knowledge ingestion and retrieval
 4. Ideation
 5. Copy generation
 6. Validation and refinement
 7. Platform adaptation and packaging
 8. Review and scheduling
 9. Community management
 10. Listening and analytics
 11. Reporting
 12. Workflow composition
 13. Evaluation and hardening
 
 ## Current phase
EVALUATION AND HARDENING
 
 ## Current task
T026 - production_hardening_pass
 
 ## Assumptions
 - Backend‑first implementation is acceptable.  
 - Mock adapters are acceptable before real provider integrations.  
 - Human review is required before publishing or sending replies.  
 - Initial retrieval and ranking can be simple.
 
 ## Progress log
- [x] T001 initialize_project_structure
- [x] T002 implement_skill_contract_and_registry
- [x] T003 implement_brand_profile_schema_and_parsers
- [x] T004 implement_text_normalization_primitives
- [x] T005 implement_document_ingestion_primitives
- [x] T006 implement_retrieval_primitives
- [x] T007 implement_ideation_primitives
- [x] T008 implement_copy_generation_primitives
- [x] T009 implement_copy_validation_primitives
- [x] T010 implement_copy_refinement_primitives
- [x] T011 implement_platform_profiles_and_adapters
- [x] T012 implement_content_package_assembly
- [x] T013 implement_review_and_approval_primitives
- [x] T014 implement_scheduling_payload_generation
- [x] T015 implement_publisher_adapters
- [x] T016 implement_community_reply_primitives
- [x] T017 implement_moderation_and_escalation_primitives
- [x] T018 implement_social_listening_ingestion_primitives
- [x] T019 implement_analytics_ingestion_primitives
- [x] T020 implement_reporting_primitives
- [x] T021 implement_workflow_engine
- [x] T022 implement_end_to_end_content_workflow
- [x] T023 implement_end_to_end_community_workflow
- [x] T024 implement_end_to_end_reporting_workflow
- [x] T025 implement_evaluation_harness
- [x] T026 production_hardening_pass
 
 ## Working protocol for each task
 1. Restate objective  
 2. Define modules and schemas  
 3. Implement MVP  
 4. Add tests  
 5. Update docs  
 6. Mark task status  
 7. Write next‑step recommendation
 
 ## Decision log
- T001 established a Python package foundation with strict config validation, JSON logging, explicit base errors, and a healthcheck bootstrap path.
- T002 added typed skill contracts, standardized execution metadata/result envelopes, an explicit registry with failure normalization, and a deterministic dummy skill.
- T003 added a typed BrandProfile schema with deterministic JSON/Markdown parsers and explicit validation errors for downstream skills.
- T004 added deterministic text normalization primitives (cleanup, sentence splitting, metrics, language heuristics, basic entities) with edge-case unit tests.
- T005 added modular document ingestion primitives for markdown/txt/json inputs that normalize into DocumentRecord/ChunkRecord outputs with fixture-backed tests.
- T006 added deterministic retrieval primitives with a vector store interface, in-memory ranking, filter support, and context-bundle confidence signaling.
- T007 added deterministic ideation primitives with structured idea records, relevance scoring, funnel-stage mapping, deduplication, and rationale generation.
- T008 added modular deterministic copy generation primitives (hook/title/caption/CTA/hashtags) that consume ideas and brand rules with schema-typed outputs.
- T009 added deterministic copy validation primitives with machine-readable issue reports, scoring, readability/risk checks, CTA checks, and forbidden-phrase detection.
- T010 added targeted deterministic copy refinement primitives for risk removal, shortening/simplification, brand alignment cleanup, and CTA strengthening in chainable operations.
- T011 added centralized platform profiles and deterministic adaptation primitives that transform generic copy into platform-constrained outputs with rationale metadata.
- T012 added deterministic content package assembly primitives that unify source copy, platform adaptations, provenance, metadata, and review-ready draft state.
- T013 added deterministic review and approval primitives with explicit task creation, auditable decisions, and publishability guardrails.
- T014 added deterministic scheduling primitives with timezone-safe validation, publish payload generation, scheduler job records, and explicit ready-for-publish state transitions.
- T015 added publisher adapter interface and deterministic mock publish flow with normalized success/failure result records.
- T016 added deterministic community reply primitives with inbound classification, intent detection, context-aware drafting, tone checks, and escalation signaling.
- T017 added deterministic moderation scoring (toxicity/spam/sensitive/policy), configurable action thresholds, reason codes, and escalation ticket artifact generation.
- T018 added deterministic social listening ingestion primitives for mention normalization, sentiment heuristics, topic clustering, competitor reference detection, and listening summaries.
- T019 added deterministic analytics ingestion primitives for cross-platform metric normalization, engagement-rate computation, variant comparison, underperformance detection, and planning-ready summaries.
- T020 added deterministic reporting primitives that combine content artifacts, analytics summaries, listening summaries, and moderation risk signals into JSON-first reports with markdown rendering and evidence references.
- T021 added deterministic workflow-engine primitives with explicit step records, retries, failure handling, checkpoints, and an example reporting workflow sequence.
- T022 added an explicit end-to-end content workflow (brief -> retrieval -> ideation -> generation -> validation -> refinement -> adaptation -> package) with checkpointed artifacts and score-improvement validation.
- T023 added an end-to-end community workflow (inbound -> moderation gate -> reply or escalation artifact) with checkpointed auditable outputs for human review.
- T024 added an end-to-end reporting workflow with explicit listening/analytics/content synthesis steps and JSON  markdown export artifacts linked to evidence fields.
- T025 added an evaluation harness with repeatable case scorecards, baseline regression detection, and machine-readable aggregate outputs for core workflow checks.
- T026 added production hardening primitives for workflow idempotency/timeouts/dead-letters, publish rate-limiting/timeout normalization, secret redaction, and operational hardening tests.
 
 ## Risks
 - Over‑centralizing logic in workflows  
 - Too much logic hidden in prompts  
 - Schema drift across skills  
 - Premature integration with external providers  
 - Insufficient evaluation coverage for LLM‑facing skills
 
 ## Next action
Planned task sequence T001-T026 is complete; next recommendation is a stabilization release review and real provider adapter rollout plan.

## Post-plan notes
- Post-T026 stabilization added release-readiness reporting artifacts derived from evaluation suites to support go/no-go decisions in CI and release reviews.
