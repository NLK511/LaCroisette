# AGENTS.md

## Mission
Build a modular AI social media manager using a bottom‑up architecture.  
Do not build a monolithic autonomous agent. Instead, construct small, composable skills and explicit workflows.  
Complex behavior must emerge from composition.

## Core principles
1. Prefer small deterministic skills over large opaque skills.  
2. Each skill must have:
   - one responsibility
   - typed input and output schemas
   - tests
   - logging
   - explicit failure modes
3. Separate:
   - domain logic
   - LLM prompting
   - provider adapters
   - persistence
   - orchestration
4. Validate all LLM outputs against schemas.  
5. Keep external side effects behind interfaces and adapters.  
6. Store intermediate artifacts for observability.  
7. Keep humans in the loop for approval‑sensitive actions.  
8. Never skip directly to high‑level workflows before primitives are stable.  
9. Prefer incremental delivery over ambitious redesigns.  
10. Every change must leave the codebase in a runnable, testable state.

## Non‑goals for v1
- fully autonomous publishing  
- hidden stateful agent logic  
- giant end‑to‑end prompts  
- advanced paid ads optimization  
- fully automated legal decisions

## Execution policy
When working on a task:
1. Restate the objective.  
2. Identify module boundaries.  
3. Define or update schemas.  
4. Implement the minimal viable version.  
5. Add or update tests.  
6. Add docs or examples.  
7. Update PLANS.md.  
8. Mark progress in TASKS.yaml.

Do not merge multiple unrelated tasks into one large implementation.  
Do not ask for clarification unless blocked by correctness or safety.  
Make reasonable assumptions and document them in PLANS.md.

## Code quality rules
- Use strong typing where available.  
- Prefer pure functions when possible.  
- Keep files focused and reasonably small.  
- Avoid hidden business logic inside prompts.  
- Version prompt templates.  
- Add docstrings for public modules.  
- Add structured logs around skill execution and workflow steps.  
- Preserve backward compatibility for stable schemas when practical.

## Testing rules
- Every task must include unit tests.  
- Workflow tasks must include at least one integration test.  
- LLM‑facing skills must validate output schemas.  
- Add regression tests for prompt‑sensitive skills when practical.

## Architecture rules
Organize code into modules such as:
- core
- skills
- workflows
- providers
- storage
- api
- tests
- docs

Use interfaces for:
- llm provider
- embedding provider
- vector store
- publisher
- scheduler
- storage backends

## Skill design rules
Each skill should expose:
- name
- version
- description
- input schema
- output schema
- execute()

Each skill result should include:
- success
- data
- warnings
- errors
- metadata

Metadata should include:
- run_id
- timestamps
- duration
- skill name/version
- dependency artifacts if relevant

## Workflow design rules
Workflows must be explicit step sequences or graphs.  
Workflows should support:
- input validation
- step outputs
- retries
- failure handling
- manual checkpoints
- auditable progress

## Human‑in‑the‑loop rules
Do not auto‑publish content in v1.  
Do not auto‑send replies in v1.  
Do not auto‑approve risky content.  
Create review packages and escalation artifacts instead.

## Documentation rules
Keep these files updated:
- AGENTS.md
- PLANS.md
- TASKS.yaml
- docs/ARCHITECTURE.md
- docs/DECISIONS.md

## Definition of done
A task is done only if:
- implementation exists
- tests pass
- docs/examples are updated
- PLANS.md is updated
- TASKS.yaml status is updated