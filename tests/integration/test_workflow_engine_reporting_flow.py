from dataclasses import replace
from datetime import UTC, datetime

from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.moderation_escalation import moderate_message
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.workflows.examples import run_reporting_example_workflow


def test_reporting_example_workflow_runs_with_auditable_outputs() -> None:
    source_copy = CopyUnits(
        hook="Hook",
        title="Title",
        caption="Caption Learn more",
        cta="Learn more",
        hashtags=["#ai"],
    )
    adapted_items = [
        PlatformAdaptedCopy(
            platform="linkedin",
            title="Title",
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
        provenance=ContentProvenance(idea_id="idea-x", generation_path="test", artifact_refs=[]),
    )
    approved_package = replace(package, review_state="approved")

    result = run_reporting_example_workflow(
        period_label="2026-W11",
        report_kind="weekly",
        content_packages=[approved_package],
        raw_mentions=[
            {
                "id": "m1",
                "platform": "x",
                "author": "sam",
                "text": "Love this #ai",
                "created_at": datetime.now(UTC).isoformat(),
            }
        ],
        raw_metrics=[
            {"post_id": "p1", "platform": "linkedin", "impressions": 1000, "likes": 80, "comments": 20}
        ],
        moderation_decisions=[moderate_message(message_id="m1", text="Need legal advice").decision],
        competitors=["Acme"],
    )

    assert result.status == "success"
    assert "assemble_report" in result.outputs
    bundle = result.outputs["assemble_report"]
    assert bundle.report.summary["report_kind"] == "weekly"
    assert "## Evidence" in bundle.markdown
    assert result.checkpoints
