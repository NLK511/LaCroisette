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