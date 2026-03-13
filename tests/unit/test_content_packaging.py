from __future__ import annotations

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy


def _source_copy() -> CopyUnits:
    return CopyUnits(
        hook="Hook",
        title="Title",
        caption="Caption text Learn more",
        cta="Learn more",
        hashtags=["#education"],
    )


def _adapted(platform: str) -> PlatformAdaptedCopy:
    return PlatformAdaptedCopy(
        platform=platform,
        title="Title",
        caption="Platform caption",
        cta="Learn more",
        hashtags=["#education"],
        rationale="Adapted",
    )


def test_assemble_content_package_returns_stable_schema() -> None:
    package = assemble_content_package(
        source_copy=_source_copy(),
        adapted_items=[_adapted("linkedin"), _adapted("x")],
        metadata={"campaign": "q2"},
        provenance=ContentProvenance(
            idea_id="idea_1",
            generation_path="ideation->copy->adapt",
            artifact_refs=["idea:idea_1"],
        ),
    )

    assert package.package_id
    assert package.review_state == "draft"
    assert set(package.adapted_copy.keys()) == {"linkedin", "x"}


def test_assemble_content_package_requires_adapted_items() -> None:
    with pytest.raises(ValidationError, match="at least one adapted copy"):
        assemble_content_package(
            source_copy=_source_copy(),
            adapted_items=[],
            metadata={},
            provenance=ContentProvenance(idea_id="idea_1", generation_path="x", artifact_refs=[]),
        )


def test_assemble_content_package_requires_provenance_idea_id() -> None:
    with pytest.raises(ValidationError, match="idea_id"):
        assemble_content_package(
            source_copy=_source_copy(),
            adapted_items=[_adapted("linkedin")],
            metadata={},
            provenance=ContentProvenance(idea_id=" ", generation_path="x", artifact_refs=[]),
        )
