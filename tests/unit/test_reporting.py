from datetime import UTC, datetime

import pytest

from lacroisette.skills.analytics_ingestion import AnalyticsSummary
from lacroisette.skills.content_packaging import ContentPackage, ContentProvenance
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.moderation_escalation import ModerationDecision, ModerationSignal
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.skills.reporting import build_structured_report, render_report_markdown
from lacroisette.skills.social_listening import ListeningSummary


def _content_package(package_id: str, review_state: str) -> ContentPackage:
    copy = CopyUnits(hook="h", title="t", caption="caption", cta="Learn more", hashtags=["#x"])
    adapted = {
        "linkedin": PlatformAdaptedCopy(
            platform="linkedin", title="t", caption="caption", cta="Learn more", hashtags=["#x"], rationale="r"
        )
    }
    return ContentPackage(
        package_id=package_id,
        created_at=datetime.now(UTC).isoformat(),
        review_state=review_state,
        source_copy=copy,
        adapted_copy=adapted,
        metadata={},
        provenance=ContentProvenance(idea_id="idea_1", generation_path="flow", artifact_refs=[]),
    )


def _decision(message_id: str, action: str, reason_codes: list[str]) -> ModerationDecision:
    return ModerationDecision(
        message_id=message_id,
        action=action,
        allow_response=action == "allow",
        reason_codes=reason_codes,
        signals=[ModerationSignal(code="spam", score=0.4, reason="x")],
    )


def test_build_structured_report_outputs_json_and_markdown() -> None:
    bundle = build_structured_report(
        period_label="2026-W05",
        report_kind="weekly",
        content_packages=[_content_package("pkg-1", "approved"), _content_package("pkg-2", "draft")],
        listening_summary=ListeningSummary(
            total_mentions=10,
            sentiment_breakdown={"positive": 4, "neutral": 3, "negative": 3},
            top_topics=["#ai"],
            top_competitors=["acme"],
            trending_hashtags=["#ai", "#growth"],
        ),
        analytics_summary=AnalyticsSummary(
            total_posts=3,
            average_engagement_rate=0.08,
            top_post_id="post-1",
            underperforming_post_ids=["post-3"],
            winning_patterns=["high-share content formats"],
            platform_breakdown={"linkedin": 2, "x": 1},
        ),
        moderation_decisions=[_decision("m-1", "escalate", ["policy_risk"])],
    )

    assert bundle.report.summary["content_packages_total"] == 2
    assert bundle.report.open_risks
    assert bundle.report.evidence
    assert "# Weekly Report - 2026-W05" in bundle.markdown
    assert "## Evidence" in bundle.markdown


def test_render_report_markdown_handles_no_open_risks() -> None:
    bundle = build_structured_report(
        period_label="2026-01",
        report_kind="monthly",
        content_packages=[_content_package("pkg-1", "approved")],
        listening_summary=ListeningSummary(
            total_mentions=5,
            sentiment_breakdown={"positive": 4, "neutral": 1, "negative": 0},
            top_topics=["#launch"],
            top_competitors=[],
            trending_hashtags=[],
        ),
        analytics_summary=AnalyticsSummary(
            total_posts=2,
            average_engagement_rate=0.12,
            top_post_id="post-9",
            underperforming_post_ids=[],
            winning_patterns=["strong CTA performance"],
            platform_breakdown={"linkedin": 1, "instagram": 1},
        ),
        moderation_decisions=[_decision("m-1", "allow", [])],
    )

    rendered = render_report_markdown(bundle.report)

    assert "## Open Risks" in rendered
    assert "- none" in rendered


def test_build_structured_report_rejects_invalid_kind() -> None:
    with pytest.raises(ValueError, match="report_kind"):
        build_structured_report(
            period_label="2026-W10",
            report_kind="daily",
            content_packages=[],
            listening_summary=ListeningSummary(
                total_mentions=1,
                sentiment_breakdown={"positive": 1, "neutral": 0, "negative": 0},
                top_topics=[],
                top_competitors=[],
                trending_hashtags=[],
            ),
            analytics_summary=AnalyticsSummary(
                total_posts=1,
                average_engagement_rate=0.1,
                top_post_id="p1",
                underperforming_post_ids=[],
                winning_patterns=["steady baseline engagement"],
                platform_breakdown={"x": 1},
            ),
            moderation_decisions=[],
        )
