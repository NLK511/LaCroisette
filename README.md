# LaCroisette

Modular AI social media manager built from composable skills and explicit workflows.

## Foundation bootstrap (T001)

This repository includes the initial backend foundation:
- modular package layout (`core`, `api`, `skills`, `workflows`, `providers`, `storage`)
- strict configuration loader
- structured JSON logger
- base error types
- healthcheck API primitive and CLI entrypoint

## Skill contract and registry MVP (T002)

Implemented primitives for composable skill execution:
- typed skill contract (`name`, `version`, `description`, schemas, `execute()`)
- standardized `SkillResult` envelope (`success`, `data`, `warnings`, `errors`, `metadata`)
- execution metadata (`run_id`, timestamps, duration, skill name/version, artifacts)
- explicit in-memory `SkillRegistry` with registration, lookup, invocation, and failure normalization
- deterministic `EchoSkill` example with schema-like typed input/output dataclasses


## Brand profile schema and parsers (T003)

Implemented brand primitives for downstream copy and validation skills:
- typed `BrandProfile` schema
- JSON parser with explicit shape validation
- Markdown parser using section headers (`##`) and bullet normalization
- explicit validation errors for missing/invalid fields

## Text normalization primitives (T004)

Implemented deterministic text primitives for downstream ingestion/generation:
- formatting cleanup and normalization
- sentence splitting
- basic text metrics
- lightweight language detection heuristic (`en`/`es`/`fr`/`unknown`)
- basic entity extraction (mentions, hashtags, URLs)

## Document ingestion primitives (T005)

Implemented deterministic ingestion stages for markdown/txt/json sources:
- source-type detection from file extension
- normalized `DocumentRecord` generation
- deterministic `ChunkRecord` generation with stable IDs
- fixture coverage for brand guide, FAQ, brief, and product sheet inputs

## Retrieval primitives (T006)

Implemented deterministic retrieval building blocks:
- query embedding payload creation
- vector store interface plus in-memory implementation
- ranked chunk retrieval with optional document filters
- context bundle assembly with low-confidence signaling

## Ideation primitives (T007)

Implemented deterministic idea generation from brief  brand  context:
- typed `IdeaInput` and `IdeaRecord` schemas
- content-pillar and post-angle composition
- funnel stage mapping and relevance scoring
- duplicate filtering and rationale generation

## Copy generation primitives (T008)

Implemented deterministic copy-unit generation from idea  brand context:
- typed `CopyInput` and `CopyUnits` schemas
- hook, title, caption, CTA, and hashtag generation
- forbidden phrase cleanup in captions
- CTA sourcing from brand preferences

## Copy validation primitives (T009)

Implemented deterministic copy validation and feedback reporting:
- typed `CopyFeedbackReport` and `ValidationIssue` schemas
- checks for forbidden phrases, CTA presence, CTA preference, and risky claim terms
- readability warning checks tied to voice rules
- machine-readable metrics and numeric score

## Copy refinement primitives (T010)

Implemented deterministic targeted refinement operations:
- risky-claim removal
- shortening/simplification
- brand-alignment cleanup (forbidden phrase removal)
- CTA strengthening and append-if-missing
- operation-chaining metadata via `applied_operations`

## Platform adaptation primitives (T011)

Implemented deterministic platform profiles and adaptation:
- typed `PlatformProfile` and `PlatformAdaptedCopy` schemas
- centralized profile limits and formatting rules
- platform adaptation for LinkedIn, X, and Instagram
- rationale metadata describing adaptation constraints

## Content package assembly primitives (T012)

Implemented deterministic package assembly artifacts:
- typed `ContentProvenance` and `ContentPackage` schemas
- package assembly from source copy  platform-adapted copy
- deterministic package IDs
- explicit review state initialization (`draft`)

## Review and approval primitives (T013)

Implemented deterministic review lifecycle primitives:
- typed `ReviewTask`, `ReviewDecision`, and `ReviewOutcome` schemas
- explicit approval/rejection state transitions
- reviewer assignment checks and auditable decision metadata
- publishability guardrail (`approved` state required)

## Scheduling payload primitives (T014)

Implemented deterministic scheduling primitives:
- typed `PublishPayload` and `SchedulerJob` schemas
- approval-gated scheduling
- timezone-safe validation (UTC-only in v1)
- explicit scheduler state transition (`ready_for_publish`)

## Publisher adapter primitives (T015)

Implemented deterministic publisher adapter primitives:
- typed `PublishResult` and `PublishBatchResult` schemas
- `PublisherAdapter` interface
- `MockPublisherAdapter` with normalized success/failure behavior
- integration path from approved scheduler jobs to mock publish results

## Community reply primitives (T016)

Implemented deterministic community reply packaging:
- typed `InboundMessage` and `ReplyPackage` schemas
- inbound classification and intent detection
- context-aware reply drafting using retrieval bundles
- tone checks and escalation signaling for risky cases

## Local run

```bash
PYTHONPATH=src python -m lacroisette.main
```

## Tests

```bash
pytest
```


## Moderation and escalation primitives (T017)

Implemented deterministic moderation and escalation controls:
- typed moderation schemas (`ModerationThresholds`, `ModerationSignal`, `ModerationDecision`)
- configurable thresholds for `flag`/`escalate`/`block` actions
- machine-readable reason codes for toxicity, spam, sensitive topics, and policy risk
- escalation ticket artifact generation for human review workflows


## Social listening ingestion primitives (T018)

Implemented deterministic listening ingestion primitives:
- typed listening schemas (`MentionRecord`, `MentionCluster`, `ListeningSummary`)
- normalization across mock provider payload shapes (`platform/source/network`, `author/username/user`, `text/body/message`)
- sentiment heuristics, topic clustering, competitor reference detection, and trending hashtag extraction
- integration-ready summary artifacts for downstream reporting workflows


## Analytics ingestion primitives (T019)

Implemented deterministic analytics ingestion primitives:
- typed analytics schemas (`NormalizedPostMetrics`, `VariantComparison`, `AnalyticsSummary`)
- cross-platform metric normalization (`platform/network`, `impressions/views`, `comments/replies`, `shares/reposts`)
- engagement-rate computation with sparse metric handling
- variant comparison, underperformance detection, and planning-ready summary outputs


## Reporting primitives (T020)

Implemented deterministic reporting primitives:
- typed reporting schemas (`ReportEvidence`, `StructuredReport`, `ReportingBundle`)
- JSON-first report assembly from content, listening, analytics, and moderation-risk artifacts
- deterministic recommendation/open-risk/evidence generation
- markdown rendering from structured report outputs for human-readable reporting


## Workflow engine primitives (T021)

Implemented deterministic workflow runtime primitives:
- typed workflow engine schemas (`WorkflowStep`, `StepRunRecord`, `WorkflowRunResult`)
- explicit step execution with retries, failure handling, checkpoints, and auditable run metadata
- deterministic example reporting workflow composition in `workflows/examples.py`
- integration and unit tests validating workflow behavior and inspectable outputs


## End-to-end content workflow (T022)

Implemented deterministic brief-to-content-package workflow composition:
- explicit step sequence using `workflows.engine` with checkpoints
- uses existing primitives only (brand, ingestion/retrieval, ideation, generation, validation, refinement, adaptation, packaging)
- stores intermediate artifacts in workflow outputs/checkpoints
- verifies validation-after-refinement score preservation/improvement in tests


## End-to-end community workflow (T023)

Implemented deterministic inbound-message workflow composition:
- explicit step sequence using `workflows.engine` with checkpoints
- moderation-gated branching to reply output or escalation artifact
- human-reviewable outputs (`reply_package` or escalation ticket  moderation decision)
- integration and unit tests covering safe and risky inbound paths


## End-to-end reporting workflow (T024)

Implemented deterministic reporting workflow composition:
- explicit step sequence using `workflows.engine` for listening, analytics, content snapshotting, and report assembly
- coherent structured report outputs with recommendations and evidence fields
- deterministic JSON and markdown exports from a single report bundle
- unit and integration coverage for end-to-end reporting exports


## Evaluation harness (T025)

Implemented deterministic evaluation harness primitives:
- typed evaluation schemas (`EvaluationCase`, `EvaluationCaseResult`, `EvaluationSuiteResult`)
- repeatable benchmark execution with configurable run counts
- regression detection against baseline scorecards
- machine-readable suite outputs for CI and downstream analysis


## Production hardening pass (T026)

Implemented deterministic production-hardening primitives:
- workflow idempotency keys, per-step timeouts, and dead-letter artifacts for failed steps
- mock publisher operational guards (rate-limiting and timeout-normalized failure codes)
- secret redaction and shared hardening utilities (`IdempotencyStore`, `FixedWindowRateLimiter`)
- hardening-focused unit tests for recoverability and operational safety behavior


## Release readiness reporting utilities

Added deterministic release-readiness report utilities on top of the evaluation harness:
- structured `ReleaseReadinessReport` artifacts from evaluation-suite results
- deterministic release gate summary derived from score thresholds, failed cases, and regressions
- machine-readable readiness output for CI/release review workflows
