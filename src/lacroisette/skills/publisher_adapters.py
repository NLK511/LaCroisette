"""Publisher adapter interfaces and mock publish implementation."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib

from lacroisette.core.hardening import FixedWindowRateLimiter
from lacroisette.core.logger import get_logger
from lacroisette.skills.scheduling import SchedulerJob


@dataclass(frozen=True)
class PublishResult:
    """Normalized publish result record."""

    success: bool
    platform: str
    external_id: str | None
    error_code: str | None
    error_message: str | None


@dataclass(frozen=True)
class PublishBatchResult:
    """Publish batch output for scheduler jobs."""

    job_id: str
    results: list[PublishResult]


class PublisherAdapter:
    """Publisher adapter interface."""

    def publish_job(self, job: SchedulerJob) -> PublishBatchResult:
        """Publish all payloads in a scheduler job."""
        raise NotImplementedError


class MockPublisherAdapter(PublisherAdapter):
    """Mock publisher with deterministic success/failure behavior."""

    def __init__(self, *, max_payloads_per_batch: int = 10, timeout_tag: str = "#timeout") -> None:
        self.max_payloads_per_batch = max_payloads_per_batch
        self.timeout_tag = timeout_tag.lower()
        self._rate_limiter = FixedWindowRateLimiter(max_events=max_payloads_per_batch, window_seconds=60)

    def publish_job(self, job: SchedulerJob) -> PublishBatchResult:
        logger = get_logger("lacroisette.skills.publisher_adapters")
        logger.info(f"mock_publish_started job_id={job.job_id} payloads={len(job.payloads)}")

        results: list[PublishResult] = []
        for payload in job.payloads:
            if not self._rate_limiter.allow(job.job_id):
                results.append(
                    PublishResult(
                        success=False,
                        platform=payload.platform,
                        external_id=None,
                        error_code="MOCK_RATE_LIMITED",
                        error_message="Mock publish rate limit exceeded",
                    )
                )
                continue

            tags = [tag.lower() for tag in payload.hashtags]
            if self.timeout_tag in tags:
                results.append(
                    PublishResult(
                        success=False,
                        platform=payload.platform,
                        external_id=None,
                        error_code="MOCK_TIMEOUT",
                        error_message="Mock provider timeout simulated by hashtag",
                    )
                )
                continue

            if "#fail" in tags:
                results.append(
                    PublishResult(
                        success=False,
                        platform=payload.platform,
                        external_id=None,
                        error_code="MOCK_PUBLISH_REJECTED",
                        error_message="Mock publish rejected due to #fail tag",
                    )
                )
                continue

            external_id = hashlib.sha256(
                f"{job.job_id}|{payload.platform}|{payload.caption}".encode("utf-8")
            ).hexdigest()[:12]
            results.append(
                PublishResult(
                    success=True,
                    platform=payload.platform,
                    external_id=external_id,
                    error_code=None,
                    error_message=None,
                )
            )

        failures = sum(1 for item in results if not item.success)
        logger.info(f"mock_publish_finished job_id={job.job_id} results={len(results)} failures={failures}")
        return PublishBatchResult(job_id=job.job_id, results=results)
