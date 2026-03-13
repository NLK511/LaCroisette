from __future__ import annotations

from datetime import UTC, datetime, timedelta

from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.skills.publisher_adapters import MockPublisherAdapter
from lacroisette.skills.review_approval import apply_review_decision, create_review_task
from lacroisette.skills.scheduling import create_scheduler_job


def _scheduler_job(include_fail_tag: bool = False):
    source = CopyUnits(hook="h", title="t", caption="Caption Learn more", cta="Learn more", hashtags=["#x"])
    tags = ["#x", "#fail"] if include_fail_tag else ["#x"]
    adapted = [
        PlatformAdaptedCopy(platform="linkedin", title="t", caption="c", cta="Learn more", hashtags=tags, rationale="r")
    ]
    package = assemble_content_package(
        source_copy=source,
        adapted_items=adapted,
        metadata={},
        provenance=ContentProvenance(idea_id="idea_1", generation_path="x", artifact_refs=[]),
    )
    task = create_review_task(package, "alice")
    approved = apply_review_decision(package, task, reviewer="alice", decision="approved", summary="ok").package
    scheduled = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
    return create_scheduler_job(approved, scheduled_at_iso=scheduled, timezone="UTC")


def test_mock_publisher_adapter_success() -> None:
    adapter = MockPublisherAdapter()
    job = _scheduler_job(False)

    result = adapter.publish_job(job)

    assert result.job_id == job.job_id
    assert result.results[0].success is True
    assert result.results[0].external_id


def test_mock_publisher_adapter_normalizes_failure() -> None:
    adapter = MockPublisherAdapter()
    job = _scheduler_job(True)

    result = adapter.publish_job(job)

    assert result.results[0].success is False
    assert result.results[0].error_code == "MOCK_PUBLISH_REJECTED"


def test_mock_publisher_adapter_rate_limit_and_timeout_paths() -> None:
    adapter = MockPublisherAdapter(max_payloads_per_batch=1)
    job = _scheduler_job(False)

    payload = job.payloads[0]
    timeout_payload = payload.__class__(
        package_id=payload.package_id,
        platform=payload.platform,
        caption=payload.caption,
        cta=payload.cta,
        hashtags=["#timeout"],
    )
    limited_payload = payload.__class__(
        package_id=payload.package_id,
        platform=payload.platform,
        caption=payload.caption,
        cta=payload.cta,
        hashtags=["#x"],
    )
    job_with_two = job.__class__(
        job_id=job.job_id,
        package_id=job.package_id,
        scheduled_at_utc=job.scheduled_at_utc,
        timezone=job.timezone,
        state=job.state,
        payloads=[timeout_payload, limited_payload],
    )

    result = adapter.publish_job(job_with_two)

    assert result.results[0].error_code == "MOCK_TIMEOUT"
    assert result.results[1].error_code == "MOCK_RATE_LIMITED"
