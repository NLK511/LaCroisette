"""Deterministic content package assembly primitives."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib

from lacroisette.core.errors import ValidationError
from lacroisette.core.logger import get_logger
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy


@dataclass(frozen=True)
class ContentProvenance:
    """Provenance metadata for assembled package."""

    idea_id: str
    generation_path: str
    artifact_refs: list[str]


@dataclass(frozen=True)
class ContentPackage:
    """Standardized content package artifact."""

    package_id: str
    created_at: str
    review_state: str
    source_copy: CopyUnits
    adapted_copy: dict[str, PlatformAdaptedCopy]
    metadata: dict[str, str]
    provenance: ContentProvenance


def assemble_content_package(
    *,
    source_copy: CopyUnits,
    adapted_items: list[PlatformAdaptedCopy],
    metadata: dict[str, str],
    provenance: ContentProvenance,
) -> ContentPackage:
    """Assemble deterministic content package for review workflows."""

    logger = get_logger("lacroisette.skills.content_packaging")
    logger.info("content_package_assembly_started")

    if not adapted_items:
        raise ValidationError("at least one adapted copy is required")
    if not provenance.idea_id.strip():
        raise ValidationError("provenance idea_id must not be empty")

    adapted_by_platform: dict[str, PlatformAdaptedCopy] = {}
    for item in adapted_items:
        adapted_by_platform[item.platform] = item

    canonical = (
        source_copy.title
        + "|"
        + source_copy.caption
        + "|"
        + ",".join(sorted(adapted_by_platform.keys()))
        + "|"
        + provenance.idea_id
    )
    package_id = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]

    package = ContentPackage(
        package_id=package_id,
        created_at=datetime.now(UTC).isoformat(),
        review_state="draft",
        source_copy=source_copy,
        adapted_copy=adapted_by_platform,
        metadata=metadata,
        provenance=provenance,
    )
    logger.info(f"content_package_assembly_finished package_id={package.package_id}")
    return package
