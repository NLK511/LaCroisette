"""Deterministic reporting primitives for weekly/monthly summaries."""

from __future__ import annotations

from dataclasses import dataclass

from lacroisette.core.logger import get_logger
from lacroisette.skills.analytics_ingestion import AnalyticsSummary
from lacroisette.skills.content_packaging import ContentPackage
from lacroisette.skills.moderation_escalation import ModerationDecision
from lacroisette.skills.social_listening import ListeningSummary


@dataclass(frozen=True)
class ReportEvidence:
    """Evidence reference artifact for report traceability."""

    source: str
    reference_id: str
    detail: str


@dataclass(frozen=True)
class StructuredReport:
    """JSON-first report artifact used by workflows and exports."""

    period_label: str
    report_kind: str
    summary: dict[str, str | int | float]
    recommendations: list[str]
    open_risks: list[str]
    evidence: list[ReportEvidence]


@dataclass(frozen=True)
class ReportingBundle:
    """Combined report outputs for machine and human consumption."""

    report: StructuredReport
    markdown: str


def build_structured_report(
    *,
    period_label: str,
    report_kind: str,
    content_packages: list[ContentPackage],
    listening_summary: ListeningSummary,
    analytics_summary: AnalyticsSummary,
    moderation_decisions: list[ModerationDecision],
) -> ReportingBundle:
    """Build JSON-first report and markdown rendering from deterministic inputs."""

    if report_kind not in {"weekly", "monthly"}:
        raise ValueError("report_kind must be one of: weekly, monthly")
    if not period_label.strip():
        raise ValueError("period_label must not be empty")

    logger = get_logger("lacroisette.skills.reporting")
    logger.info(
        f"report_build_started kind={report_kind} period={period_label} "
        f"content_packages={len(content_packages)} moderation_events={len(moderation_decisions)}"
    )

    approved_count = sum(1 for package in content_packages if package.review_state == "approved")
    drafted_count = sum(1 for package in content_packages if package.review_state != "approved")

    escalated = [decision for decision in moderation_decisions if decision.action in {"escalate", "block"}]
    flagged = [decision for decision in moderation_decisions if decision.action == "flag"]

    summary: dict[str, str | int | float] = {
        "period": period_label,
        "report_kind": report_kind,
        "content_packages_total": len(content_packages),
        "content_packages_approved": approved_count,
        "content_packages_pending_or_rejected": drafted_count,
        "analytics_average_engagement_rate": analytics_summary.average_engagement_rate,
        "analytics_top_post_id": analytics_summary.top_post_id or "none",
        "listening_total_mentions": listening_summary.total_mentions,
        "listening_negative_mentions": listening_summary.sentiment_breakdown.get("negative", 0),
        "risk_escalations": len(escalated),
        "risk_flags": len(flagged),
    }

    open_risks: list[str] = []
    if escalated:
        open_risks.append(f"{len(escalated)} escalated moderation events require human review")
    if listening_summary.sentiment_breakdown.get("negative", 0) > listening_summary.total_mentions * 0.4:
        open_risks.append("negative sentiment ratio exceeded 40%")
    if analytics_summary.underperforming_post_ids:
        open_risks.append(
            "underperforming posts detected: " + ", ".join(analytics_summary.underperforming_post_ids[:5])
        )

    recommendations = _build_recommendations(listening_summary, analytics_summary, open_risks)
    evidence = _build_evidence(content_packages, analytics_summary, moderation_decisions)

    report = StructuredReport(
        period_label=period_label,
        report_kind=report_kind,
        summary=summary,
        recommendations=recommendations,
        open_risks=open_risks,
        evidence=evidence,
    )
    markdown = render_report_markdown(report)

    logger.info(
        f"report_build_finished kind={report_kind} period={period_label} "
        f"recommendations={len(recommendations)} open_risks={len(open_risks)} evidence={len(evidence)}"
    )
    return ReportingBundle(report=report, markdown=markdown)


def _build_recommendations(
    listening_summary: ListeningSummary,
    analytics_summary: AnalyticsSummary,
    open_risks: list[str],
) -> list[str]:
    recommendations: list[str] = []

    if listening_summary.trending_hashtags:
        recommendations.append(
            "Lean into trending hashtags: " + ", ".join(listening_summary.trending_hashtags[:3])
        )

    if analytics_summary.winning_patterns:
        recommendations.append(
            "Double down on winning patterns: " + ", ".join(analytics_summary.winning_patterns[:2])
        )

    if analytics_summary.underperforming_post_ids:
        recommendations.append(
            "Refresh low performers with new hooks/CTAs: "
            + ", ".join(analytics_summary.underperforming_post_ids[:3])
        )

    if open_risks:
        recommendations.append("Run weekly risk-review checkpoint with human approvers")

    if not recommendations:
        recommendations.append("Maintain current cadence and continue collecting evidence")

    return recommendations


def _build_evidence(
    content_packages: list[ContentPackage],
    analytics_summary: AnalyticsSummary,
    moderation_decisions: list[ModerationDecision],
) -> list[ReportEvidence]:
    evidence: list[ReportEvidence] = []

    for package in content_packages[:5]:
        evidence.append(
            ReportEvidence(
                source="content_package",
                reference_id=package.package_id,
                detail=f"review_state={package.review_state}",
            )
        )

    if analytics_summary.top_post_id:
        evidence.append(
            ReportEvidence(
                source="analytics",
                reference_id=analytics_summary.top_post_id,
                detail="top post by engagement rate",
            )
        )

    for decision in moderation_decisions[:5]:
        evidence.append(
            ReportEvidence(
                source="moderation",
                reference_id=decision.message_id,
                detail=f"action={decision.action}; reasons={','.join(decision.reason_codes) or 'none'}",
            )
        )

    return evidence


def render_report_markdown(report: StructuredReport) -> str:
    """Render deterministic markdown from a structured report."""

    lines: list[str] = [
        f"# {report.report_kind.title()} Report - {report.period_label}",
        "",
        "## Summary",
    ]

    for key, value in sorted(report.summary.items()):
        lines.append(f"- **{key}**: {value}")

    lines.append("")
    lines.append("## Recommendations")
    for item in report.recommendations:
        lines.append(f"- {item}")

    lines.append("")
    lines.append("## Open Risks")
    if report.open_risks:
        for risk in report.open_risks:
            lines.append(f"- {risk}")
    else:
        lines.append("- none")

    lines.append("")
    lines.append("## Evidence")
    for item in report.evidence:
        lines.append(f"- {item.source}:{item.reference_id} - {item.detail}")

    return "\n".join(lines)
