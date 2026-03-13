from __future__ import annotations

from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.copy_refinement import RefinementInput, refine_copy


def _brand() -> BrandProfile:
    return BrandProfile(
        brand_name="LaCroisette",
        voice_rules=["Be clear"],
        forbidden_phrases=["guaranteed returns"],
        preferred_cta_patterns=["Learn more"],
    )


def test_refine_copy_removes_risky_claims_and_forbidden_phrases() -> None:
    copy = CopyUnits(
        hook="h",
        title="t",
        caption="This guaranteed returns program is always effective. guaranteed returns Learn more",
        cta="Learn more",
        hashtags=["#x"],
    )

    result = refine_copy(RefinementInput(copy=copy, brand=_brand()))

    assert "guaranteed" not in result.copy.caption.lower()
    assert "always" not in result.copy.caption.lower()
    assert "remove_risky_claims" in result.applied_operations


def test_refine_copy_shortens_long_caption() -> None:
    long_caption = " ".join(["word"] * 40)
    copy = CopyUnits(hook="h", title="t", caption=long_caption, cta="Learn more", hashtags=["#x"])

    result = refine_copy(RefinementInput(copy=copy, brand=_brand()))

    assert len(result.copy.caption.split()) <= 25
    assert "shorten_and_simplify" in result.applied_operations


def test_refine_copy_strengthens_cta_and_appends_if_missing() -> None:
    copy = CopyUnits(hook="h", title="t", caption="Clear value statement.", cta="Buy now", hashtags=["#x"])

    result = refine_copy(RefinementInput(copy=copy, brand=_brand()))

    assert result.copy.cta == "Learn more"
    assert "learn more" in result.copy.caption.lower()
    assert "strengthen_cta" in result.applied_operations
