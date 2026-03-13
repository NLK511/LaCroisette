"""Deterministic copy generation primitives from idea artifacts."""

from __future__ import annotations

from dataclasses import dataclass
import re

from lacroisette.core.errors import ValidationError
from lacroisette.core.logger import get_logger
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.ideation import IdeaRecord


@dataclass(frozen=True)
class CopyInput:
    """Input schema for copy generation primitives."""

    idea: IdeaRecord
    brand: BrandProfile


@dataclass(frozen=True)
class CopyUnits:
    """Generated copy units for a single idea."""

    hook: str
    title: str
    caption: str
    cta: str
    hashtags: list[str]


def generate_copy_units(payload: CopyInput) -> CopyUnits:
    """Generate deterministic copy components from idea + brand profile."""

    logger = get_logger("lacroisette.skills.copy_generation")
    if not payload.idea.title.strip():
        raise ValidationError("idea title must not be empty")
    if not payload.brand.preferred_cta_patterns:
        raise ValidationError("brand preferred_cta_patterns must not be empty")

    logger.info(f"copy_generation_started idea_id={payload.idea.idea_id}")

    hook = _build_hook(payload.idea, payload.brand)
    title = _build_title(payload.idea)
    cta = _build_cta(payload.brand)
    caption = _build_caption(payload.idea, payload.brand, cta)
    hashtags = _build_hashtags(payload.idea)

    logger.info(f"copy_generation_finished idea_id={payload.idea.idea_id}")
    return CopyUnits(hook=hook, title=title, caption=caption, cta=cta, hashtags=hashtags)


def _build_hook(idea: IdeaRecord, brand: BrandProfile) -> str:
    voice = brand.voice_rules[0] if brand.voice_rules else "clear"
    return f"{idea.post_angle.title()} insight: {idea.title} ({voice.lower()} tone)"


def _build_title(idea: IdeaRecord) -> str:
    return f"{idea.content_pillar.title()} | {idea.title}"


def _build_caption(idea: IdeaRecord, brand: BrandProfile, cta: str) -> str:
    opening = f"{idea.rationale}"
    safe_opening = _remove_forbidden_phrases(opening, brand.forbidden_phrases)
    return f"{safe_opening} {cta}".strip()


def _build_cta(brand: BrandProfile) -> str:
    return brand.preferred_cta_patterns[0].strip()


def _build_hashtags(idea: IdeaRecord) -> list[str]:
    base = re.findall(r"[A-Za-z0-9]+", f"{idea.content_pillar} {idea.funnel_stage} {idea.post_angle}")
    tags = [f"#{token.lower()}" for token in base if token]
    deduped: list[str] = []
    seen: set[str] = set()
    for tag in tags:
        if tag in seen:
            continue
        seen.add(tag)
        deduped.append(tag)
    return deduped[:5]


def _remove_forbidden_phrases(text: str, forbidden_phrases: list[str]) -> str:
    cleaned = text
    for phrase in forbidden_phrases:
        if phrase.strip():
            cleaned = re.sub(re.escape(phrase), "", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", cleaned).strip()
