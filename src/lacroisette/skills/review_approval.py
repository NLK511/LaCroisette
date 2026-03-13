"""Deterministic review and approval primitives for content packages."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib

from lacroisette.core.errors import ValidationError
from lacroisette.core.logger import get_logger
from lacroisette.skills.content_packaging import ContentPackage


@dataclass(frozen=True)
class ReviewTask:
    """Explicit review task for a content package."""

    review_id: str
    package_id: str
    reviewer: str
    status: str
    created_at: str


@dataclass(frozen=True)
class ReviewDecision:
    """Review decision with auditable context."""

    review_id: str
    reviewer: str
    decision: str
    summary: str
    feedback: list[str]
    decided_at: str


@dataclass(frozen=True)
class ReviewOutcome:
    """Result of applying review decision to package state."""

    package: ContentPackage
    decision: ReviewDecision


def create_review_task(package: ContentPackage, reviewer: str) -> ReviewTask:
    """Create explicit review task for draft package."""

    if package.review_state != "draft":
        raise ValidationError("review tasks can only be created for draft packages")
    if not reviewer.strip():
        raise ValidationError("reviewer must not be empty")

    review_id = hashlib.sha256(f"{package.package_id}|{reviewer}".encode("utf-8")).hexdigest()[:16]
    return ReviewTask(
        review_id=review_id,
        package_id=package.package_id,
        reviewer=reviewer.strip(),
        status="pending",
        created_at=datetime.now(UTC).isoformat(),
    )


def apply_review_decision(
    package: ContentPackage,
    task: ReviewTask,
    *,
    reviewer: str,
    decision: str,
    summary: str,
    feedback: list[str] | None = None,
) -> ReviewOutcome:
    """Apply approval/rejection decision with explicit state transitions."""

    logger = get_logger("lacroisette.skills.review_approval")
    logger.info(f"review_decision_started package_id={package.package_id} review_id={task.review_id}")

    if task.package_id != package.package_id:
        raise ValidationError("review task does not match package")
    if reviewer.strip() != task.reviewer:
        raise ValidationError("decision reviewer must match assigned reviewer")
    if decision not in {"approved", "rejected"}:
        raise ValidationError("decision must be 'approved' or 'rejected'")
    if not summary.strip():
        raise ValidationError("decision summary must not be empty")

    next_state = "approved" if decision == "approved" else "rejected"

    updated_metadata = dict(package.metadata)
    updated_metadata["last_review_id"] = task.review_id
    updated_metadata["last_reviewer"] = reviewer.strip()
    updated_metadata["last_decision"] = decision

    updated_package = ContentPackage(
        package_id=package.package_id,
        created_at=package.created_at,
        review_state=next_state,
        source_copy=package.source_copy,
        adapted_copy=package.adapted_copy,
        metadata=updated_metadata,
        provenance=package.provenance,
    )

    review_decision = ReviewDecision(
        review_id=task.review_id,
        reviewer=reviewer.strip(),
        decision=decision,
        summary=summary.strip(),
        feedback=feedback or [],
        decided_at=datetime.now(UTC).isoformat(),
    )

    logger.info(
        f"review_decision_finished package_id={package.package_id} decision={decision} state={next_state}"
    )
    return ReviewOutcome(package=updated_package, decision=review_decision)


def ensure_publishable(package: ContentPackage) -> None:
    """Guardrail: only approved packages are publishable."""

    if package.review_state != "approved":
        raise ValidationError("package is not approved for publishing")
