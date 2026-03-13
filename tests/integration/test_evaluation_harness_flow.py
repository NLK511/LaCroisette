from pathlib import Path

from lacroisette.workflows.evaluation import (
    EvaluationCase,
    build_release_readiness_report,
    run_evaluation_suite,
)
from lacroisette.workflows.examples import run_content_example_workflow, run_community_example_workflow


FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"
BRAND_JSON = '{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}'


def test_evaluation_harness_runs_repeatable_workflow_scorecards() -> None:
    def content_case() -> dict[str, object]:
        run = run_content_example_workflow(
            brand_profile_json=BRAND_JSON,
            brief_file_path=str(FIXTURE_DIR / "brief.json"),
            query="educational campaign tutorials",
            brief_prompt="Create educational campaign ideas",
            platforms=["linkedin", "x"],
            metadata={"campaign": "q2"},
        )
        before = run.outputs["validate_before_refine"]
        after = run.outputs["validate_after_refine"]
        return {
            "score": 1.0 if after.score >= before.score else 0.0,
            "checks": {
                "workflow_success": run.status == "success",
                "score_not_degraded": after.score >= before.score,
            },
            "artifacts": {"package_id": run.outputs["adapt_and_package"].package_id},
        }

    def community_case() -> dict[str, object]:
        run = run_community_example_workflow(
            brand_profile_json=BRAND_JSON,
            message_id="safe-01",
            author="alex",
            inbound_text="How do I get started with onboarding?",
            context_texts=["Start with the onboarding guide."],
        )
        outcome = run.outputs["produce_outcome"]
        return {
            "score": 1.0 if outcome["mode"] == "reply" else 0.0,
            "checks": {
                "workflow_success": run.status == "success",
                "human_reviewable_output": outcome["reply_package"] is not None or outcome["escalation_ticket"] is not None,
            },
            "artifacts": {"mode": outcome["mode"]},
        }

    suite = run_evaluation_suite(
        suite_name="workflow_regression_suite",
        repeats=2,
        cases=[
            EvaluationCase(case_id="content_workflow_case", description="content flow", runner=content_case, minimum_score=0.9),
            EvaluationCase(case_id="community_workflow_case", description="community flow", runner=community_case, minimum_score=0.9),
        ],
    )

    assert suite.total_cases == 2
    assert suite.failed_cases == 0
    assert suite.overall_score >= 0.9


def test_evaluation_harness_builds_release_readiness_report() -> None:
    suite = run_evaluation_suite(
        suite_name="minimal_suite",
        cases=[
            EvaluationCase(
                case_id="stable_case",
                description="stable",
                minimum_score=0.8,
                runner=lambda: {"score": 0.95, "checks": {"ok": True}, "artifacts": {}},
            )
        ],
        repeats=2,
    )

    report = build_release_readiness_report(suite, required_overall_score=0.9)

    assert report.release_ready is True
    assert report.regressions == []
    assert "Release ready" in report.summary
