from __future__ import annotations

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.ideation import IdeaInput, generate_ideas
from lacroisette.skills.retrieval import ContextBundle


def _brand() -> BrandProfile:
    return BrandProfile(
        brand_name="LaCroisette",
        voice_rules=["Be clear", "Be warm"],
        forbidden_phrases=["guaranteed returns"],
        preferred_cta_patterns=["Learn more"],
    )


def test_generate_ideas_returns_multiple_structured_ideas() -> None:
    payload = IdeaInput(
        brief="Build educational tutorials for product adoption and community trust",
        brand=_brand(),
        context_bundle=ContextBundle(query="q", hits=[], low_confidence=False, warnings=[]),
    )

    ideas = generate_ideas(payload)

    assert len(ideas) >= 2
    assert all(idea.rationale for idea in ideas)
    assert all(idea.relevance_score >= 0.2 for idea in ideas)


def test_generate_ideas_filters_weak_ideas_when_threshold_is_high() -> None:
    payload = IdeaInput(
        brief="generic update",
        brand=_brand(),
        context_bundle=ContextBundle(query="q", hits=[], low_confidence=False, warnings=[]),
    )

    ideas = generate_ideas(payload, min_relevance=0.5)

    assert ideas == []


def test_generate_ideas_rejects_empty_brief() -> None:
    payload = IdeaInput(
        brief="  ",
        brand=_brand(),
        context_bundle=ContextBundle(query="q", hits=[], low_confidence=False, warnings=[]),
    )

    with pytest.raises(ValidationError, match="brief must not be empty"):
        generate_ideas(payload)
