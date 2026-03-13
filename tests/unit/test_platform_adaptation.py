from __future__ import annotations

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.platform_adaptation import adapt_copy_to_platform, get_platform_profile


def _copy() -> CopyUnits:
    return CopyUnits(
        hook="Hook",
        title="Title",
        caption="A" * 500,
        cta="Learn more",
        hashtags=["#Education", "#Product", "#Community", "#Extra"],
    )


def test_get_platform_profile_rejects_unknown() -> None:
    with pytest.raises(ValidationError, match="unsupported platform"):
        get_platform_profile("myspace")


def test_adapt_copy_to_platform_for_x_applies_limits() -> None:
    adapted = adapt_copy_to_platform(_copy(), "x")

    assert adapted.platform == "x"
    assert len(adapted.caption) <= 260
    assert len(adapted.hashtags) <= 2
    assert all(tag == tag.lower() for tag in adapted.hashtags)


def test_adapt_copy_to_platform_for_linkedin_applies_limits() -> None:
    adapted = adapt_copy_to_platform(_copy(), "linkedin")

    assert adapted.platform == "linkedin"
    assert len(adapted.caption) <= 700
    assert len(adapted.hashtags) <= 3
    assert "caption<=" in adapted.rationale
