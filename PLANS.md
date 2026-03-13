# PLANS.md

## Project
Modular AI Social Media Manager

## Objective
Implement the system incrementally using bottom‑up composable skills.  
Avoid monolithic agent logic.

## Current operating rules
- Follow AGENTS.md strictly.  
- Work from TASKS.yaml in dependency order.  
- Do not skip unfinished dependencies.  
- Keep each commit/task scoped and testable.
- After finishing a task, create a dedicated commit before starting the next task.
- If a remote is configured, push each completed-task commit promptly.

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
FOUNDATION

## Current task
T001 - initialize_project_structure

## Assumptions
- Backend‑first implementation is acceptable.  
- Mock adapters are acceptable before real provider integrations.  
- Human review is required before publishing or sending replies.  
- Initial retrieval and ranking can be simple.

## Progress log
- [ ] T001 initialize_project_structure
- [ ] T002 implement_skill_contract_and_registry
- [ ] T003 implement_brand_profile_schema_and_parsers
- [ ] T004 implement_text_normalization_primitives
- [ ] T005 implement_document_ingestion_primitives
- [ ] T006 implement_retrieval_primitives
- [ ] T007 implement_ideation_primitives
- [ ] T008 implement_copy_generation_primitives
- [ ] T009 implement_copy_validation_primitives
- [ ] T010 implement_copy_refinement_primitives
- [ ] T011 implement_platform_profiles_and_adapters
- [ ] T012 implement_content_package_assembly
- [ ] T013 implement_review_and_approval_primitives
- [ ] T014 implement_scheduling_payload_generation
- [ ] T015 implement_publisher_adapters
- [ ] T016 implement_community_reply_primitives
- [ ] T017 implement_moderation_and_escalation_primitives
- [ ] T018 implement_social_listening_ingestion_primitives
- [ ] T019 implement_analytics_ingestion_primitives
- [ ] T020 implement_reporting_primitives
- [ ] T021 implement_workflow_engine
- [ ] T022 implement_end_to_end_content_workflow
- [ ] T023 implement_end_to_end_community_workflow
- [ ] T024 implement_end_to_end_reporting_workflow
- [ ] T025 implement_evaluation_harness
- [ ] T026 production_hardening_pass

## Working protocol for each task
1. Restate objective  
2. Define modules and schemas  
3. Implement MVP  
4. Add tests  
5. Update docs  
6. Mark task status  
7. Write next‑step recommendation

## Decision log
Add concise architecture and implementation decisions here as the project evolves.

## Risks
- Over‑centralizing logic in workflows  
- Too much logic hidden in prompts  
- Schema drift across skills  
- Premature integration with external providers  
- Insufficient evaluation coverage for LLM‑facing skills

## Next action
Start T001.