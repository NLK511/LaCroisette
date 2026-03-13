"""Deterministic targeted copy refinement primitives."""

from __future__ import annotations

from dataclasses import dataclass
import re

from lacroisette.core.logger import get_logger
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.copy_generation import CopyUnits


@dataclass(frozen=True)
class RefinementInput:
    """Input schema for copy refinement."""

    copy: CopyUnits
    brand: BrandProfile


@dataclass(frozen=True)
class RefinementResult:
    """Output schema for refined copy and applied operations."""

    copy: CopyUnits
    applied_operations: list[str]


def refine_copy(input_data: RefinementInput) -> RefinementResult:
    """Apply deterministic chained refinements for quality/safety improvements."""

    logger = get_logger("lacroisette.skills.copy_refinement")
    logger.info("copy_refinement_started")

    copy = input_data.copy
    operations: list[str] = []

    caption = copy.caption
    new_caption = _remove_risky_claims(caption)
    if new_caption != caption:
        operations.append("remove_risky_claims")
        caption = new_caption

    new_caption = _shorten_and_simplify(caption, max_words=24)
    if new_caption != caption:
        operations.append("shorten_and_simplify")
        caption = new_caption

    new_caption = _enforce_brand_alignment(caption, input_data.brand)
    if new_caption != caption:
        operations.append("enforce_brand_alignment")
        caption = new_caption

    strengthened_cta = _strengthen_cta(copy.cta, input_data.brand)
    if strengthened_cta != copy.cta:
        operations.append("strengthen_cta")

    if strengthened_cta.lower() not in caption.lower():
        cta_words = len(strengthened_cta.split())
        caption = _shorten_and_simplify(caption, max_words=max(1, 24 - cta_words))
        caption = f"{caption} {strengthened_cta}".strip()
        operations.append("append_cta")

    refined = CopyUnits(
        hook=copy.hook,
        title=copy.title,
        caption=caption,
        cta=strengthened_cta,
        hashtags=copy.hashtags,
    )

    logger.info(f"copy_refinement_finished operations={len(operations)}")
    return RefinementResult(copy=refined, applied_operations=operations)


def _remove_risky_claims(text: str) -> str:
    risky_patterns = [r"\bguaranteed\b", r"\balways\b", r"\bnever fail\b", r"\brisk-free\b"]
    cleaned = text
    for pattern in risky_patterns:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", cleaned).strip()


def _shorten_and_simplify(text: str, *, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    trimmed = " ".join(words[:max_words])
    if trimmed and trimmed[-1] not in ".!?":
        trimmed += "."
    return trimmed


def _enforce_brand_alignment(text: str, brand: BrandProfile) -> str:
    cleaned = text
    for phrase in brand.forbidden_phrases:
        if phrase.strip():
            cleaned = re.sub(re.escape(phrase), "", cleaned, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", cleaned).strip()


def _strengthen_cta(cta: str, brand: BrandProfile) -> str:
    if brand.preferred_cta_patterns:
        return brand.preferred_cta_patterns[0].strip()
    return cta.strip()
