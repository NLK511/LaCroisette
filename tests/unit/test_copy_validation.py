from __future__ import annotations

from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.copy_validation import validate_copy_units


def _brand() -> BrandProfile:
    return BrandProfile(
        brand_name="LaCroisette",
        voice_rules=["Be clear"],
        forbidden_phrases=["guaranteed returns"],
        preferred_cta_patterns=["Learn more"],
    )


def test_validate_copy_units_passes_for_clean_copy() -> None:
    copy = CopyUnits(
        hook="How-to insight",
        title="Education | Tutorial",
        caption="Clear steps for better onboarding. Learn more",
        cta="Learn more",
        hashtags=["#education"],
    )

    report = validate_copy_units(copy, _brand())

    assert report.valid is True
    assert report.issues == []
    assert report.score == 100.0


def test_validate_copy_units_flags_forbidden_phrase_and_missing_cta() -> None:
    copy = CopyUnits(
        hook="Hook",
        title="Title",
        caption="This guarantees guaranteed returns for everyone.",
        cta="Learn more",
        hashtags=["#x"],
    )

    report = validate_copy_units(copy, _brand())
    codes = [issue.code for issue in report.issues]

    assert report.valid is False
    assert "forbidden_phrase" in codes
    assert "cta_missing" in codes


def test_validate_copy_units_flags_non_preferred_cta_and_claim_risk() -> None:
    copy = CopyUnits(
        hook="Hook",
        title="Title",
        caption="This is always the best path. Buy now",
        cta="Buy now",
        hashtags=["#x"],
    )

    report = validate_copy_units(copy, _brand())
    codes = [issue.code for issue in report.issues]

    assert "cta_not_preferred" in codes
    assert "claim_risk" in codes
