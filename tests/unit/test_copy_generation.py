from __future__ import annotations

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.copy_generation import CopyInput, generate_copy_units
from lacroisette.skills.ideation import IdeaRecord


def _brand() -> BrandProfile:
    return BrandProfile(
        brand_name="LaCroisette",
        voice_rules=["Be clear"],
        forbidden_phrases=["guaranteed returns"],
        preferred_cta_patterns=["Learn more"],
    )


def _idea() -> IdeaRecord:
    return IdeaRecord(
        idea_id="idea_1",
        title="Education how-to: tutorials & adoption",
        content_pillar="education",
        post_angle="how-to",
        funnel_stage="awareness",
        relevance_score=0.62,
        rationale="Explain practical steps without guaranteed returns claims.",
    )


def test_generate_copy_units_returns_all_components() -> None:
    units = generate_copy_units(CopyInput(idea=_idea(), brand=_brand()))

    assert units.hook
    assert units.title
    assert units.caption
    assert units.cta == "Learn more"
    assert units.hashtags


def test_generate_copy_units_removes_forbidden_phrases_from_caption() -> None:
    units = generate_copy_units(CopyInput(idea=_idea(), brand=_brand()))

    assert "guaranteed returns" not in units.caption.lower()


def test_generate_copy_units_rejects_empty_idea_title() -> None:
    bad_idea = IdeaRecord(
        idea_id="i",
        title=" ",
        content_pillar="education",
        post_angle="how-to",
        funnel_stage="awareness",
        relevance_score=0.5,
        rationale="x",
    )
    with pytest.raises(ValidationError, match="idea title must not be empty"):
        generate_copy_units(CopyInput(idea=bad_idea, brand=_brand()))
