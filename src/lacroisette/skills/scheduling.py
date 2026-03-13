"""Deterministic scheduling payload generation primitives."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib

from lacroisette.core.errors import ValidationError
from lacroisette.core.logger import get_logger
from lacroisette.skills.content_packaging import ContentPackage


@dataclass(frozen=True)
class PublishPayload:
    """Publish payload for downstream publisher adapters."""

    package_id: str
    platform: str
    caption: str
    cta: str
    hashtags: list[str]


@dataclass(frozen=True)
class SchedulerJob:
    """Scheduled publish job record."""

    job_id: str
    package_id: str
    scheduled_at_utc: str
    timezone: str
    state: str
    payloads: list[PublishPayload]


def create_scheduler_job(
    package: ContentPackage,
    *,
    scheduled_at_iso: str,
    timezone: str,
) -> SchedulerJob:
    """Create scheduling job from approved package with timezone-safe validation."""

    logger = get_logger("lacroisette.skills.scheduling")
    logger.info(f"scheduling_started package_id={package.package_id}")

    if package.review_state != "approved":
        raise ValidationError("only approved packages can be scheduled")

    scheduled_at = _parse_datetime(scheduled_at_iso)
    if timezone.strip().upper() != "UTC":
        raise ValidationError("only UTC timezone is supported in v1 scheduling primitive")

    now = datetime.now(UTC)
    if scheduled_at <= now:
        raise ValidationError("scheduled_at must be in the future")

    payloads = [
        PublishPayload(
            package_id=package.package_id,
            platform=platform,
            caption=adapted.caption,
            cta=adapted.cta,
            hashtags=adapted.hashtags,
        )
        for platform, adapted in sorted(package.adapted_copy.items())
    ]

    canonical = package.package_id + scheduled_at.isoformat() + timezone.strip().upper()
    job_id = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]

    logger.info(f"scheduling_finished package_id={package.package_id} job_id={job_id}")
    return SchedulerJob(
        job_id=job_id,
        package_id=package.package_id,
        scheduled_at_utc=scheduled_at.isoformat(),
        timezone="UTC",
        state="ready_for_publish",
        payloads=payloads,
    )


def _parse_datetime(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValidationError("scheduled_at must be ISO-8601 datetime") from exc

    if parsed.tzinfo is None:
        raise ValidationError("scheduled_at must include timezone offset")
    return parsed.astimezone(UTC)
