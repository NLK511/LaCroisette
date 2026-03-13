"""Deterministic copy validation primitives."""

from __future__ import annotations

from dataclasses import dataclass
import re

from lacroisette.core.logger import get_logger
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.text_primitives import text_metrics


@dataclass(frozen=True)
class ValidationIssue:
    """Single actionable validation issue."""

    code: str
    severity: str
    message: str


@dataclass(frozen=True)
class CopyFeedbackReport:
    """Machine-readable validation report for generated copy."""

    valid: bool
    issues: list[ValidationIssue]
    score: float
    metrics: dict[str, float]


def validate_copy_units(copy: CopyUnits, brand: BrandProfile) -> CopyFeedbackReport:
    """Validate brand alignment and quality constraints for copy units."""

    logger = get_logger("lacroisette.skills.copy_validation")
    logger.info("copy_validation_started")

    issues: list[ValidationIssue] = []

    caption_lower = copy.caption.lower()
    for phrase in brand.forbidden_phrases:
        if phrase.strip() and phrase.lower() in caption_lower:
            issues.append(
                ValidationIssue(
                    code="forbidden_phrase",
                    severity="error",
                    message=f"Caption contains forbidden phrase: '{phrase}'",
                )
            )

    if copy.cta.strip() and copy.cta.strip() not in brand.preferred_cta_patterns:
        issues.append(
            ValidationIssue(
                code="cta_not_preferred",
                severity="warning",
                message="CTA is not in preferred brand CTA patterns",
            )
        )

    if not copy.cta.strip() or copy.cta.strip().lower() not in copy.caption.lower():
        issues.append(
            ValidationIssue(
                code="cta_missing",
                severity="error",
                message="Caption must include CTA text",
            )
        )

    if _contains_claim_risk(copy.caption):
        issues.append(
            ValidationIssue(
                code="claim_risk",
                severity="warning",
                message="Caption includes potentially risky claim language",
            )
        )

    if brand.voice_rules:
        voice_hint = brand.voice_rules[0].lower()
        if voice_hint == "be clear" and _long_sentence_present(copy.caption):
            issues.append(
                ValidationIssue(
                    code="readability",
                    severity="warning",
                    message="Caption may violate clarity voice rule due to long sentence",
                )
            )

    metrics_obj = text_metrics(copy.caption)
    metrics = {
        "char_count": float(metrics_obj.char_count),
        "word_count": float(metrics_obj.word_count),
        "sentence_count": float(metrics_obj.sentence_count),
        "avg_word_length": float(metrics_obj.avg_word_length),
    }

    score = _compute_score(issues)
    valid = not any(issue.severity == "error" for issue in issues)

    logger.info(f"copy_validation_finished valid={valid} issues={len(issues)} score={score:.1f}")
    return CopyFeedbackReport(valid=valid, issues=issues, score=score, metrics=metrics)


def _contains_claim_risk(text: str) -> bool:
    risky_terms = ["guaranteed", "always", "never fail", "risk-free", "no downside"]
    lower = text.lower()
    return any(term in lower for term in risky_terms)


def _long_sentence_present(text: str) -> bool:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    for sentence in sentences:
        words = re.findall(r"[A-Za-z0-9']+", sentence)
        if len(words) > 24:
            return True
    return False


def _compute_score(issues: list[ValidationIssue]) -> float:
    score = 100.0
    for issue in issues:
        if issue.severity == "error":
            score -= 30
        elif issue.severity == "warning":
            score -= 10
    return max(score, 0.0)
