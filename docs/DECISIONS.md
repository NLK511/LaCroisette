# Decisions

## ADR‑001
**Use bottom‑up composable skills instead of a monolithic agent.**

**Reason:**
- easier testing
- easier debugging
- better observability
- safer external actions

## ADR‑002
**Use AGENTS.md + PLANS.md + TASKS.yaml as the control plane.**

**Reason:**
- persistent repo‑local instructions
- long‑horizon continuity
- machine‑readable execution queue

## ADR‑003
**Do not auto‑publish or auto‑send replies in v1.**

**Reason:**
- reduces operational and reputational risk
- supports human review checkpoints

## ADR‑004
**All LLM outputs must be schema‑validated.**

**Reason:**
- enables reliable composition
- improves workflow safety
- reduces downstream failures
## ADR‑005
**Bootstrap with a minimal Python service entrypoint and deterministic healthcheck contract.**

**Reason:**
- keeps the foundation runnable from day one
- provides a stable integration seam for future API/workflow layers
- enables test-first expansion of modular capabilities

## ADR‑006
**Use a standardized skill result envelope and centralized registry invocation path.**

**Reason:**
- keeps skill execution observable and auditable
- normalizes failures without hiding explicit error messages
- enables deterministic composition and testing across future workflows

## ADR‑007
**Support both JSON and markdown brand profile inputs with a single normalized schema.**

**Reason:**
- lets teams author brand guidance in practical formats without changing downstream skill contracts
- keeps normalization deterministic and fully testable
- makes validation failures explicit and actionable early in the pipeline

## ADR‑008
**Use deterministic local heuristics for v1 text normalization primitives before external NLP dependencies.**

**Reason:**
- keeps primitive behavior predictable and testable
- avoids provider coupling in foundational layers
- creates a stable baseline to compare future NLP/LLM-assisted improvements

## ADR‑009
**Use deterministic ingestion and chunk IDs for source documents in v1.**

**Reason:**
- makes ingestion outputs reproducible across runs
- simplifies regression testing and retrieval debugging
- supports artifact-level observability for downstream workflows

## ADR‑010
**Use deterministic token-overlap retrieval as the baseline before external embedding/vector providers.**

**Reason:**
- keeps retrieval behavior transparent and reproducible during foundation tasks
- allows fast local tests for ranking/filter/empty-confidence paths
- provides an adapter seam for later real embedding/vector integrations

## ADR‑011
**Use deterministic rule-based ideation primitives before LLM-assisted ideation.**

**Reason:**
- provides a stable baseline for evaluating future LLM ideation quality
- keeps rationale and scoring auditable during foundation stages
- enables repeatable regression tests for idea selection and filtering

## ADR‑012
**Use deterministic modular copy-unit generation before prompt-driven copy generation.**

**Reason:**
- keeps copy outputs reproducible and easy to test in early phases
- enforces explicit brand-rule application in deterministic code paths
- provides a stable baseline for future LLM-assisted generation evaluations

## ADR‑013
**Use deterministic copy validation reports before model-based evaluation.**

**Reason:**
- ensures actionable validation outputs are stable and auditable
- keeps failure modes explicit for refinement workflows
- provides baseline signals for future hybrid validator designs

## ADR‑014
**Use deterministic targeted rewrite operations for copy refinement before model-based rewriting.**

**Reason:**
- keeps refinement effects measurable and testable by operation type
- improves auditability of how validation issues are addressed
- creates a reliable baseline for future hybrid rewrite strategies

## ADR‑015
**Centralize platform rules in typed profiles and deterministic adapters before provider integrations.**

**Reason:**
- keeps platform constraints explicit and testable
- avoids scattering adaptation logic across workflows
- provides clear seams for future platform-specific publisher adapters

## ADR‑016
**Use deterministic content package assembly as the canonical pre-review artifact.**

**Reason:**
- standardizes handoff between generation and review/scheduling phases
- preserves provenance and metadata for auditability
- supports multiple generation/adaptation paths with one stable package schema

## ADR‑017
**Use explicit review-task and approval-decision artifacts before scheduling/publishing transitions.**

**Reason:**
- enforces human-in-the-loop controls in v1
- preserves auditable approval/rejection history
- prevents accidental publishing of unapproved packages

## ADR‑018
**Use approval-gated deterministic scheduling records before live publisher integrations.**

**Reason:**
- preserves human-in-the-loop controls before external side effects
- standardizes scheduler job artifacts for later adapters
- keeps timezone validation explicit and testable in v1

## ADR‑019
**Introduce publisher adapters with a deterministic mock implementation before real platform publishing.**

**Reason:**
- keeps external effects isolated behind interfaces
- enables end-to-end validation without third-party dependencies
- normalizes publish failures for workflow-level handling

## ADR‑020
**Use deterministic community reply packaging before model-driven reply generation.**

**Reason:**
- keeps risky escalation paths explicit and testable
- preserves human oversight for sensitive conversations
- enables stable baseline behavior for future reply-generation upgrades


## ADR‑021
**Use deterministic moderation scoring with configurable thresholds and escalation artifacts before model-based safety classifiers.**

**Reason:**
- keeps moderation outcomes explainable with stable reason codes
- supports explicit human escalation workflows for risky community interactions
- provides a baseline contract for later provider-backed moderation adapters


## ADR‑022
**Use deterministic social listening normalization and heuristic summarization before provider-specific NLP pipelines.**

**Reason:**
- normalizes heterogeneous provider payloads into stable typed artifacts
- keeps sentiment/topic behavior transparent and regression-testable
- provides reliable summary inputs for downstream analytics and reporting primitives


## ADR‑023
**Use deterministic cross-platform analytics normalization and heuristic summarization before provider analytics SDK coupling.**

**Reason:**
- keeps metric contracts stable across heterogeneous platform payloads
- makes engagement and underperformance logic transparent and testable
- provides reliable reporting inputs before live provider integrations


## ADR‑024
**Use JSON-first deterministic reporting artifacts with markdown rendering as a projection layer.**

**Reason:**
- keeps reporting outputs machine-consumable for workflows and evaluations
- preserves human-readable exports without duplicating reporting logic
- keeps evidence and risk summaries auditable across report formats


## ADR‑025
**Use explicit deterministic workflow-step orchestration with auditable run records before high-level end-to-end workflow expansion.**

**Reason:**
- keeps retries/failure/checkpoint behavior transparent and testable
- avoids hidden orchestration logic while enabling composable workflow growth
- preserves inspectable intermediate artifacts for debugging and governance


## ADR‑026
**Implement end-to-end content workflow as explicit orchestrated steps over stable primitives before adding new autonomous behavior.**

**Reason:**
- keeps business logic transparent and testable at each workflow step
- reuses existing typed primitive contracts without hidden side effects
- ensures intermediate artifacts and quality checks remain auditable


## ADR‑027
**Model community workflow decisions as explicit moderation-gated branches that always yield human-reviewable artifacts.**

**Reason:**
- enforces human-in-the-loop controls for risky inbound interactions
- keeps reply/escalation branching logic deterministic and auditable
- avoids hidden auto-reply behavior while preserving fast safe-case handling


## ADR‑028
**Implement reporting workflow exports as a single structured-report source projected into JSON and markdown outputs.**

**Reason:**
- keeps report coherence across machine and human formats
- prevents recommendation/evidence drift between output channels
- simplifies downstream audit and evaluation of reporting outputs


## ADR‑029
**Adopt a deterministic evaluation harness with baseline scorecards before production hardening.**

**Reason:**
- makes workflow quality regressions measurable and repeatable
- provides machine-readable outputs for CI and release checks
- preserves transparent evidence of quality gates across iterations


## ADR‑030
**Implement production hardening through deterministic operational primitives before external provider rollout.**

**Reason:**
- improves recoverability via idempotency, retry/timeout controls, and dead-letter handling
- increases operational safety with rate limiting and normalized provider failure envelopes
- reduces leakage risk by redacting secret-like fields in operational artifacts


## ADR‑031
**Use deterministic release-readiness reports derived from evaluation suites for final go/no-go checks.**

**Reason:**
- centralizes release gates into one machine-readable artifact
- prevents ad-hoc interpretation of distributed test/evaluation outputs
- improves auditability of release decisions in CI pipelines
