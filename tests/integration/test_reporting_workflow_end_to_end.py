from dataclasses import replace
from datetime import UTC, datetime

from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.moderation_escalation import moderate_message
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.workflows.examples import run_reporting_end_to_end_workflow


def test_reporting_end_to_end_workflow_produces_coherent_export_artifacts() -> None:
    source_copy = CopyUnits(hook="h", title="t", caption="Caption Learn more", cta="Learn more", hashtags=["#ai"])
    adapted_items = [
        PlatformAdaptedCopy(
            platform="linkedin",
            title="t",
            caption="Caption Learn more",
            cta="Learn more",
            hashtags=["#ai", "#growth"],
            rationale="fit",
        )
    ]
    package = assemble_content_package(
        source_copy=source_copy,
        adapted_items=adapted_items,
        metadata={"campaign": "q2"},
        provenance=ContentProvenance(idea_id="idea-77", generation_path="integration", artifact_refs=[]),
    )
    approved = replace(package, review_state="approved")

    run = run_reporting_end_to_end_workflow(
        period_label="2026-W14",
        report_kind="weekly",
        content_packages=[approved],
        raw_mentions=[
            {"id": "m1", "platform": "x", "author": "sam", "text": "Love this #ai", "created_at": datetime.now(UTC).isoformat()},
            {"id": "m2", "platform": "x", "author": "pat", "text": "This is bad and slow #support", "created_at": datetime.now(UTC).isoformat()},
        ],
        raw_metrics=[
            {"post_id": "p1", "platform": "linkedin", "impressions": 2200, "likes": 120, "comments": 30, "shares": 25},
            {"post_id": "p2", "platform": "x", "impressions": 1600, "likes": 8, "comments": 1, "shares": 1},
        ],
        moderation_decisions=[
            moderate_message(message_id="m1", text="Need legal advice now").decision,
            moderate_message(message_id="m2", text="Thanks for the support").decision,
        ],
        competitors=["AcmeCorp"],
    )

    assert run.status == "success"
    assembled = run.outputs["assemble_report"]
    assert assembled["json_export"]["content_snapshot"]["approved_packages"] == 1
    assert assembled["json_export"]["report"].summary["report_kind"] == "weekly"
    assert "## Recommendations" in assembled["markdown_export"]
