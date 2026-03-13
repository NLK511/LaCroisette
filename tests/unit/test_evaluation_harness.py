from lacroisette.workflows.evaluation import (
    EvaluationCase,
    build_release_readiness_report,
    run_evaluation_suite,
)


def test_run_evaluation_suite_aggregates_scores_and_checks() -> None:
    case = EvaluationCase(
        case_id="case_a",
        description="happy path",
        minimum_score=0.7,
        runner=lambda: {"score": 0.9, "checks": {"artifact_present": True}, "artifacts": {"id": "x"}},
    )

    result = run_evaluation_suite(suite_name="suite", cases=[case], repeats=2)

    assert result.total_cases == 1
    assert result.passed_cases == 1
    assert result.overall_score == 0.9
    assert result.case_results[0].checks["artifact_present"] is True


def test_run_evaluation_suite_detects_regression_against_baseline() -> None:
    case = EvaluationCase(
        case_id="case_regress",
        description="regression path",
        minimum_score=0.5,
        runner=lambda: {"score": 0.6, "checks": {"stable": True}, "artifacts": {}},
    )

    result = run_evaluation_suite(
        suite_name="suite",
        cases=[case],
        baseline_scores={"case_regress": 0.8},
    )

    assert result.regressions == ["case_regress"]
    assert result.case_results[0].warnings


def test_release_readiness_report_blocks_on_failed_cases() -> None:
    case = EvaluationCase(
        case_id="case_fail",
        description="failing path",
        minimum_score=0.9,
        runner=lambda: {"score": 0.2, "checks": {"ok": False}, "artifacts": {}},
    )
    suite = run_evaluation_suite(suite_name="suite", cases=[case])

    report = build_release_readiness_report(suite, required_overall_score=0.8)

    assert report.release_ready is False
    assert report.failed_cases == ["case_fail"]


def test_run_evaluation_suite_rejects_empty_cases() -> None:
    try:
        run_evaluation_suite(suite_name="suite", cases=[])
    except ValueError as exc:
        assert "cases must not be empty" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
