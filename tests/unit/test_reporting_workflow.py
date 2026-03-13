from dataclasses import replace
from datetime import UTC, datetime

from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.moderation_escalation import moderate_message
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.workflows.examples import run_reporting_end_to_end_workflow


def _approved_package() -> object:
    source_copy = CopyUnits(hook="h", title="t", caption="Caption Learn more", cta="Learn more", hashtags=["#ai"])
    adapted_items = [
        PlatformAdaptedCopy(
            platform="linkedin",
            title="t",
            caption="Caption Learn more",
            cta="Learn more",
            hashtags=["#ai"],
            rationale="fit",
        )
    ]
    package = assemble_content_package(
        source_copy=source_copy,
        adapted_items=adapted_items,
        metadata={"campaign": "spring"},
        provenance=ContentProvenance(idea_id="idea-1", generation_path="unit", artifact_refs=[]),
    )
    return replace(package, review_state="approved")


def test_reporting_end_to_end_workflow_emits_json_and_markdown_exports() -> None:
    result = run_reporting_end_to_end_workflow(
        period_label="2026-W12",
        report_kind="weekly",
        content_packages=[_approved_package()],
        raw_mentions=[
            {"id": "m1", "platform": "x", "author": "sam", "text": "Great launch #ai", "created_at": datetime.now(UTC).isoformat()}
        ],
        raw_metrics=[{"post_id": "p1", "platform": "linkedin", "impressions": 1000, "likes": 80, "comments": 20}],
        moderation_decisions=[moderate_message(message_id="m1", text="Need legal advice").decision],
        competitors=["Acme"],
    )

    assert result.status == "success"
    assembled = result.outputs["assemble_report"]
    assert assembled["json_export"]["report"].report_kind == "weekly"
    assert "# Weekly Report - 2026-W12" in assembled["markdown_export"]


def test_reporting_recommendations_are_linked_to_evidence() -> None:
    result = run_reporting_end_to_end_workflow(
        period_label="2026-W13",
        report_kind="weekly",
        content_packages=[_approved_package()],
        raw_mentions=[
            {"id": "m1", "platform": "x", "author": "sam", "text": "Love this tutorial #ai", "created_at": datetime.now(UTC).isoformat()}
        ],
        raw_metrics=[{"post_id": "p2", "platform": "linkedin", "impressions": 1200, "likes": 90, "comments": 30, "shares": 20}],
        moderation_decisions=[moderate_message(message_id="m2", text="All good thanks").decision],
        competitors=[],
    )

    bundle = result.outputs["assemble_report"]["bundle"]
    assert bundle.report.recommendations
    assert bundle.report.evidence
