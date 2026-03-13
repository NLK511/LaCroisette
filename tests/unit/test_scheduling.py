from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.skills.review_approval import apply_review_decision, create_review_task
from lacroisette.skills.scheduling import create_scheduler_job


def _approved_package():
    source = CopyUnits(
        hook="h",
        title="t",
        caption="Caption Learn more",
        cta="Learn more",
        hashtags=["#x"],
    )
    adapted = [
        PlatformAdaptedCopy(
            platform="linkedin",
            title="t",
            caption="c",
            cta="Learn more",
            hashtags=["#x"],
            rationale="r",
        )
    ]
    package = assemble_content_package(
        source_copy=source,
        adapted_items=adapted,
        metadata={},
        provenance=ContentProvenance(idea_id="idea_1", generation_path="x", artifact_refs=[]),
    )
    task = create_review_task(package, "alice")
    outcome = apply_review_decision(package, task, reviewer="alice", decision="approved", summary="ok")
    return outcome.package


def test_create_scheduler_job_for_approved_package() -> None:
    package = _approved_package()
    scheduled = (datetime.now(UTC) + timedelta(hours=1)).isoformat()

    job = create_scheduler_job(package, scheduled_at_iso=scheduled, timezone="UTC")

    assert job.state == "ready_for_publish"
    assert job.timezone == "UTC"
    assert job.payloads


def test_create_scheduler_job_rejects_non_approved_package() -> None:
    source = CopyUnits(hook="h", title="t", caption="c", cta="Learn more", hashtags=["#x"])
    adapted = [PlatformAdaptedCopy(platform="linkedin", title="t", caption="c", cta="Learn more", hashtags=["#x"], rationale="r")]
    package = assemble_content_package(
        source_copy=source,
        adapted_items=adapted,
        metadata={},
        provenance=ContentProvenance(idea_id="idea_1", generation_path="x", artifact_refs=[]),
    )
    scheduled = (datetime.now(UTC) + timedelta(hours=1)).isoformat()

    with pytest.raises(ValidationError, match="only approved packages"):
        create_scheduler_job(package, scheduled_at_iso=scheduled, timezone="UTC")


def test_create_scheduler_job_rejects_non_utc_timezone() -> None:
    package = _approved_package()
    scheduled = (datetime.now(UTC) + timedelta(hours=1)).isoformat()

    with pytest.raises(ValidationError, match="only UTC timezone"):
        create_scheduler_job(package, scheduled_at_iso=scheduled, timezone="America/New_York")
