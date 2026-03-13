"""Deterministic platform profiles and adaptation primitives."""

from __future__ import annotations

from dataclasses import dataclass

from lacroisette.core.errors import ValidationError
from lacroisette.core.logger import get_logger
from lacroisette.skills.copy_generation import CopyUnits


@dataclass(frozen=True)
class PlatformProfile:
    """Centralized platform formatting and limits."""

    platform: str
    max_caption_chars: int
    max_hashtags: int
    hashtag_style: str


@dataclass(frozen=True)
class PlatformAdaptedCopy:
    """Adapted copy output for a target platform."""

    platform: str
    title: str
    caption: str
    cta: str
    hashtags: list[str]
    rationale: str


PLATFORM_PROFILES: dict[str, PlatformProfile] = {
    "linkedin": PlatformProfile(
        platform="linkedin",
        max_caption_chars=700,
        max_hashtags=3,
        hashtag_style="professional",
    ),
    "x": PlatformProfile(
        platform="x",
        max_caption_chars=260,
        max_hashtags=2,
        hashtag_style="compact",
    ),
    "instagram": PlatformProfile(
        platform="instagram",
        max_caption_chars=2200,
        max_hashtags=10,
        hashtag_style="discovery",
    ),
}


def get_platform_profile(platform: str) -> PlatformProfile:
    """Return known profile or explicit validation error."""

    key = platform.strip().lower()
    if key not in PLATFORM_PROFILES:
        raise ValidationError(f"unsupported platform '{platform}'")
    return PLATFORM_PROFILES[key]


def adapt_copy_to_platform(copy: CopyUnits, platform: str) -> PlatformAdaptedCopy:
    """Adapt generic copy units to a platform profile deterministically."""

    profile = get_platform_profile(platform)
    logger = get_logger("lacroisette.skills.platform_adaptation")
    logger.info(f"platform_adaptation_started platform={profile.platform}")

    caption = _truncate_text(copy.caption, profile.max_caption_chars)
    hashtags = copy.hashtags[: profile.max_hashtags]
    if profile.platform == "linkedin":
        hashtags = [tag for tag in hashtags if len(tag) <= 25]
    elif profile.platform == "x":
        hashtags = [tag.lower() for tag in hashtags]

    rationale = (
        f"Adapted for {profile.platform} with caption<= {profile.max_caption_chars} chars, "
        f"hashtags<= {profile.max_hashtags}, style={profile.hashtag_style}."
    )

    logger.info(f"platform_adaptation_finished platform={profile.platform}")
    return PlatformAdaptedCopy(
        platform=profile.platform,
        title=copy.title,
        caption=caption,
        cta=copy.cta,
        hashtags=hashtags,
        rationale=rationale,
    )


def _truncate_text(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    truncated = text[: max_chars - 1].rstrip()
    if truncated and truncated[-1] not in ".!?":
        truncated += "…"
    return truncated
