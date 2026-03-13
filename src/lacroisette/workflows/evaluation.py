"""Deterministic evaluation harness for skills and workflows."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean
from typing import Callable

from lacroisette.core.logger import get_logger


@dataclass(frozen=True)
class EvaluationCase:
    """Single repeatable evaluation case definition."""

    case_id: str
    description: str
    runner: Callable[[], dict[str, object]]
    minimum_score: float = 0.7


@dataclass(frozen=True)
class EvaluationCaseResult:
    """Machine-readable evaluation result for one case."""

    case_id: str
    score: float
    passed: bool
    checks: dict[str, bool]
    warnings: list[str]
    artifacts: dict[str, object]
    run_count: int


@dataclass(frozen=True)
class EvaluationSuiteResult:
    """Aggregate deterministic evaluation output for regression workflows."""

    suite_name: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    overall_score: float
    regressions: list[str]
    case_results: list[EvaluationCaseResult]


@dataclass(frozen=True)
class ReleaseReadinessReport:
    """Release-readiness artifact derived from evaluation results."""

    suite_name: str
    release_ready: bool
    summary: str
    required_score: float
    overall_score: float
    failed_cases: list[str]
    regressions: list[str]


def run_evaluation_suite(
    *,
    suite_name: str,
    cases: list[EvaluationCase],
    repeats: int = 1,
    baseline_scores: dict[str, float] | None = None,
) -> EvaluationSuiteResult:
    """Run deterministic evaluation cases and return machine-readable scorecards."""

    if not suite_name.strip():
        raise ValueError("suite_name must not be empty")
    if not cases:
        raise ValueError("cases must not be empty")
    if repeats < 1:
        raise ValueError("repeats must be >= 1")

    logger = get_logger("lacroisette.workflows.evaluation")
    logger.info(f"evaluation_suite_started name={suite_name} cases={len(cases)} repeats={repeats}")

    baseline = baseline_scores or {}
    case_results: list[EvaluationCaseResult] = []
    regressions: list[str] = []

    for case in cases:
        scores: list[float] = []
        merged_checks: dict[str, bool] = {}
        warnings: list[str] = []
        latest_artifacts: dict[str, object] = {}

        for _ in range(repeats):
            output = case.runner()
            score = float(output.get("score", 0.0))
            checks = output.get("checks", {})
            artifacts = output.get("artifacts", {})

            if not isinstance(checks, dict):
                raise ValueError(f"evaluation case '{case.case_id}' must return dict checks")
            if not isinstance(artifacts, dict):
                raise ValueError(f"evaluation case '{case.case_id}' must return dict artifacts")

            scores.append(max(0.0, min(1.0, score)))
            latest_artifacts = artifacts
            for key, value in checks.items():
                merged_checks[key] = merged_checks.get(key, True) and bool(value)

        average_score = round(mean(scores), 4)
        passed = average_score >= case.minimum_score and all(merged_checks.values())

        baseline_score = baseline.get(case.case_id)
        if baseline_score is not None and average_score < baseline_score:
            regressions.append(case.case_id)
            warnings.append(f"score_regressed_from_{baseline_score}_to_{average_score}")

        case_results.append(
            EvaluationCaseResult(
                case_id=case.case_id,
                score=average_score,
                passed=passed,
                checks=merged_checks,
                warnings=warnings,
                artifacts=latest_artifacts,
                run_count=repeats,
            )
        )

    passed_cases = sum(1 for result in case_results if result.passed)
    failed_cases = len(case_results) - passed_cases
    overall_score = round(mean([result.score for result in case_results]), 4)

    logger.info(
        f"evaluation_suite_finished name={suite_name} passed={passed_cases} failed={failed_cases} regressions={len(regressions)}"
    )

    return EvaluationSuiteResult(
        suite_name=suite_name,
        total_cases=len(case_results),
        passed_cases=passed_cases,
        failed_cases=failed_cases,
        overall_score=overall_score,
        regressions=sorted(regressions),
        case_results=case_results,
    )


def build_release_readiness_report(
    suite_result: EvaluationSuiteResult,
    *,
    required_overall_score: float = 0.85,
) -> ReleaseReadinessReport:
    """Build deterministic release-readiness summary from suite results."""

    if not 0 <= required_overall_score <= 1:
        raise ValueError("required_overall_score must be between 0 and 1")

    failed_cases = [case.case_id for case in suite_result.case_results if not case.passed]
    release_ready = (
        suite_result.failed_cases == 0
        and not suite_result.regressions
        and suite_result.overall_score >= required_overall_score
    )

    if release_ready:
        summary = (
            f"Release ready: overall_score={suite_result.overall_score:.3f} "
            f"meets threshold={required_overall_score:.3f} with no regressions."
        )
    else:
        summary = (
            f"Release blocked: overall_score={suite_result.overall_score:.3f}, "
            f"failed_cases={len(failed_cases)}, regressions={len(suite_result.regressions)}."
        )

    return ReleaseReadinessReport(
        suite_name=suite_result.suite_name,
        release_ready=release_ready,
        summary=summary,
        required_score=required_overall_score,
        overall_score=suite_result.overall_score,
        failed_cases=failed_cases,
        regressions=suite_result.regressions,
    )
