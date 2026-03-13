from dataclasses import replace
from datetime import UTC, datetime

from lacroisette.skills.analytics_ingestion import ingest_post_metrics
from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.moderation_escalation import moderate_message
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.skills.reporting import build_structured_report
from lacroisette.skills.social_listening import ingest_social_mentions


def test_reporting_flow_combines_content_analytics_listening_and_risk() -> None:
    source_copy = CopyUnits(
        hook="Ship better content",
        title="Weekly content win",
        caption="Use this framework to improve engagement. Learn more",
        cta="Learn more",
        hashtags=["#ai"],
    )
    adapted = [
        PlatformAdaptedCopy(
            platform="linkedin",
            title="Weekly content win",
            caption="Use this framework to improve engagement. Learn more",
            cta="Learn more",
            hashtags=["#ai", "#growth"],
            rationale="fit profile",
        )
    ]
    package = assemble_content_package(
        source_copy=source_copy,
        adapted_items=adapted,
        metadata={"week": "2026-W07"},
        provenance=ContentProvenance(idea_id="idea-77", generation_path="integration", artifact_refs=[]),
    )
    approved = replace(package, review_state="approved")

    _, _, analytics_summary = ingest_post_metrics(
        [
            {"post_id": "post-1", "platform": "linkedin", "impressions": 2000, "likes": 90, "comments": 30, "shares": 25, "clicks": 40},
            {"post_id": "post-2", "platform": "x", "impressions": 1500, "likes": 8, "comments": 1, "shares": 1, "clicks": 2},
        ]
    )
    _, _, listening_summary = ingest_social_mentions(
        [
            {"id": "m1", "platform": "x", "author": "sam", "text": "Love the tutorial #ai", "created_at": datetime.now(UTC).isoformat()},
            {"id": "m2", "platform": "x", "author": "pat", "text": "This is bad and slow #support", "created_at": datetime.now(UTC).isoformat()},
        ],
        competitors=["AcmeCorp"],
    )
    moderation = [
        moderate_message(message_id="m1", text="Need legal advice now for this issue").decision,
        moderate_message(message_id="m2", text="Thanks for the support").decision,
    ]

    bundle = build_structured_report(
        period_label="2026-W07",
        report_kind="weekly",
        content_packages=[approved],
        listening_summary=listening_summary,
        analytics_summary=analytics_summary,
        moderation_decisions=moderation,
    )

    assert bundle.report.summary["content_packages_approved"] == 1
    assert bundle.report.summary["analytics_top_post_id"] == "post-1"
    assert bundle.report.evidence
    assert "## Recommendations" in bundle.markdown
