# Architecture

## System goal
A modular AI social media manager built from small composable skills and explicit workflows.

## Layers
1. **Core**
   - config
   - logging
   - errors
   - base schemas
   - skill runtime
   - workflow runtime

2. **Skills**
   - brand
   - text
   - ingestion
   - retrieval
   - ideation
   - copy_generation
   - copy_validation
   - copy_refinement
   - platform_adaptation
   - packaging
   - review
   - scheduling
   - community
   - moderation
   - listening
   - analytics
   - reporting

3. **Providers**
   - llm provider
   - embedding provider
   - vector store
   - publisher
   - scheduler
   - storage backends

4. **Workflows**
   - brief_to_content_package
   - incoming_comment_to_reply_package
   - approved_package_to_publish_job
   - metrics_to_weekly_report

## Design principles
- Primitive skills first
- Strict schemas
- Side effects isolated in adapters
- Human review before publishing or sending
- Structured intermediate artifacts
- Observability over magic

## Canonical artifacts
- BrandProfile
- DocumentRecord
- ChunkRecord
- ContextBundle
- IdeaRecord
- CopyFeedbackReport
- PlatformProfile
- ContentPackage
- ReviewTask
- SchedulerJob
- ReplyPackage
- ModerationDecision
- EscalationTicket
- MentionRecord
- NormalizedPostMetrics
- WeeklyReport

## Flow summary
Brief + brand + context  
-> ideas  
-> copy units  
-> validation  
-> targeted rewrites  
-> platform adaptation  
-> package assembly  
-> review  
-> scheduling  
-> publisher adapter

Inbound message  
-> classification  
-> moderation  
-> context retrieval  
-> reply draft  
-> tone/risk checks  
-> escalation or reply package

Metrics + listening + content output + risks  
-> reporting
## Foundation status
Implemented in T001:
- core config loader with validation
- core JSON logger
- base error taxonomy
- healthcheck API primitive
- CLI bootstrap entrypoint

## T002 skill runtime primitives
- `skills/contracts.py` defines typed `Skill` contract + `SkillResult` and `SkillMetadata` envelopes.
- `skills/registry.py` provides explicit registration, lookup, invocation timing, and normalized failure envelopes.
- `skills/dummy.py` provides a deterministic example skill for integration and regression tests.

## T003 brand profile primitives
- `skills/brand_profile.py` defines the `BrandProfile` schema consumed by downstream generation/validation skills.
- Includes deterministic JSON and Markdown parsing paths to normalize brand voice rules, forbidden phrases, and preferred CTA patterns.
- Validation failures are explicit to keep parser behavior auditable and testable.

## T004 text primitives
- `skills/text_primitives.py` provides deterministic normalization, sentence splitting, metrics, language heuristics, and basic entity extraction.
- Primitives are side-effect free and independently testable for stable downstream composition.

## T005 document ingestion primitives
- `skills/document_ingestion.py` ingests markdown, txt, and JSON into normalized `DocumentRecord` artifacts.
- Deterministic chunking yields `ChunkRecord` artifacts with stable IDs for downstream retrieval/ranking.
- Ingestion stages are explicit: source typing, normalization, validation, and chunking.

## T006 retrieval primitives
- `skills/retrieval.py` defines `EmbeddingPayload`, ranked `ChunkSearchResult`, and `ContextBundle` artifacts.
- Introduces a `VectorStore` interface and deterministic `InMemoryVectorStore` implementation for primitive retrieval.
- Retrieval supports document-level filtering, ranking, and low-confidence signaling for empty/weak matches.

## T007 ideation primitives
- `skills/ideation.py` defines typed ideation input/output artifacts (`IdeaInput`, `IdeaRecord`).
- Deterministic generation composes content pillars, post angles, funnel-stage mapping, relevance scoring, and deduplication.
- Output ideas include explicit rationale strings to support review and downstream generation steps.

## T008 copy generation primitives
- `skills/copy_generation.py` defines deterministic copy-unit generation from typed ideation and brand inputs.
- Copy units are modular and reusable: hook, title, caption, CTA, and hashtags.
- Brand constraints are applied deterministically (preferred CTA usage and forbidden phrase cleanup).

## T009 copy validation primitives
- `skills/copy_validation.py` validates generated copy with explicit machine-readable issue codes/severities.
- Validation covers forbidden phrases, CTA presence/preference, claim-risk language, and readability warnings.
- Output includes deterministic numeric scoring and metrics for downstream refinement workflows.

## T010 copy refinement primitives
- `skills/copy_refinement.py` introduces targeted deterministic rewrite operations for copy quality and compliance.
- Refinements are chainable and tracked via explicit `applied_operations` metadata.
- Operations cover risky-claim removal, shortening/simplification, brand-alignment cleanup, and CTA strengthening.

## T011 platform adaptation primitives
- `skills/platform_adaptation.py` defines centralized platform profiles and deterministic copy adapters.
- Generic copy can be adapted to platform-constrained outputs (LinkedIn, X, Instagram).
- Adapted outputs include explicit rationale metadata for auditability.

## T012 content package assembly primitives
- `skills/content_packaging.py` defines package/provenance schemas and deterministic assembly.
- Packages aggregate source copy, platform adaptations, metadata, and provenance into a stable artifact.
- Assembled packages initialize explicit review state for downstream approval workflows.

## T013 review and approval primitives
- `skills/review_approval.py` introduces explicit review tasks, decisions, and state transition handling.
- Decision application is auditable through decision metadata and package metadata updates.
- Publishability is guarded by explicit approval-state checks.

## T014 scheduling primitives
- `skills/scheduling.py` defines scheduling payload/job schemas and deterministic scheduling transitions.
- Scheduling is explicitly approval-gated and timezone-validated (UTC in v1).
- Generated scheduler jobs capture ready-for-publish state with per-platform publish payloads.

## T015 publisher adapter primitives
- `skills/publisher_adapters.py` defines publisher adapter interface and normalized publish result schemas.
- Includes deterministic `MockPublisherAdapter` for safe end-to-end publish flow validation.
- External side effects remain isolated behind adapter boundary.

## T016 community reply primitives
- `skills/community_reply.py` defines inbound message and reply package schemas.
- Reply flow is deterministic: classify -> intent -> context-aware draft -> tone check -> escalation signal.
- Risky inbound cases are flagged for human escalation artifacts.


## T017 moderation and escalation primitives
- `skills/moderation_escalation.py` adds deterministic moderation scoring and action classification (`allow`, `flag`, `escalate`, `block`).
- Thresholds are explicit and configurable through typed `ModerationThresholds`.
- Escalation tickets are generated as auditable artifacts for manual review paths.


## T018 social listening ingestion primitives
- `skills/social_listening.py` adds deterministic normalization of mention payloads into typed `MentionRecord` artifacts.
- Adds deterministic sentiment labeling, mention clustering, competitor reference extraction, and listening summary rollups.
- Produces stable summary artifacts for downstream analytics/reporting workflows.


## T019 analytics ingestion primitives
- `skills/analytics_ingestion.py` adds deterministic normalization of cross-platform post metrics into typed `NormalizedPostMetrics` artifacts.
- Includes deterministic engagement-rate computation, lightweight variant comparison, and underperformance detection.
- Produces planning/reporting-ready `AnalyticsSummary` outputs with platform breakdown and winning-pattern signals.


## T020 reporting primitives
- `skills/reporting.py` adds deterministic reporting assembly from content packages, analytics summaries, listening summaries, and moderation decisions.
- Produces JSON-first `StructuredReport` artifacts with explicit evidence references and open-risk lists.
- Provides deterministic markdown rendering for human-readable weekly/monthly report outputs.


## T021 workflow engine primitives
- `workflows/engine.py` adds explicit workflow step execution with retries, failure handling, checkpoints, and step-level audit records.
- Workflow outputs include inspectable artifacts (`outputs`, `checkpoints`, `errors`, and per-step records).
- `workflows/examples.py` includes an example reporting workflow sequence composed from existing deterministic skills.


## T022 end-to-end content workflow
- `workflows/examples.py` adds explicit brief-to-content-package workflow composition using existing deterministic skills only.
- Workflow captures intermediate artifacts via engine outputs/checkpoints for auditability and debugging.
- Workflow validates quality progression by comparing validation signals before vs after refinement.


## T023 end-to-end community workflow
- `workflows/examples.py` adds inbound-to-reply-or-escalation workflow composition with explicit moderation gating.
- Workflow outputs are human-reviewable and auditable through checkpoints and step outputs.
- Branching remains deterministic with explicit escalation artifacts when risk thresholds are triggered.


## T024 end-to-end reporting workflow
- `workflows/examples.py` adds explicit reporting workflow composition from normalized listening, analytics, moderation, and content artifacts.
- Workflow emits JSON and markdown exports from one deterministic report bundle to prevent format drift.
- Recommendations and evidence remain linked via structured report fields for auditable reporting outputs.


## T025 evaluation harness
- `workflows/evaluation.py` adds repeatable evaluation-case execution with score aggregation and baseline-regression detection.
- Outputs are machine-readable (`EvaluationSuiteResult`) for CI gating and auditability.
- Harness can evaluate core workflow behavior through deterministic case runners and artifact checks.


## T026 production hardening pass
- `core/hardening.py` introduces reusable idempotency, rate limiting, secret-redaction, and dead-letter utility primitives.
- `workflows/engine.py` adds idempotency-key support, step timeout controls, and dead-letter artifact emission on terminal failures.
- `skills/publisher_adapters.py` adds deterministic rate-limit and timeout normalization paths for safer adapter behavior under stress.


## Post-plan release readiness utilities
- `workflows/evaluation.py` now includes `ReleaseReadinessReport` generation from suite-level evaluation outputs.
- Readiness summaries combine score thresholds, failed case detection, and regression flags in one deterministic artifact.
