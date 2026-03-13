"""Deterministic ideation primitives built from briefs and context bundles."""

from __future__ import annotations

from dataclasses import dataclass
import re

from lacroisette.core.errors import ValidationError
from lacroisette.core.logger import get_logger
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.retrieval import ContextBundle


@dataclass(frozen=True)
class IdeaInput:
    """Input schema for ideation primitive."""

    brief: str
    brand: BrandProfile
    context_bundle: ContextBundle


@dataclass(frozen=True)
class IdeaRecord:
    """Structured idea artifact."""

    idea_id: str
    title: str
    content_pillar: str
    post_angle: str
    funnel_stage: str
    relevance_score: float
    rationale: str


PILLARS: tuple[str, ...] = ("education", "product", "community", "trust")
ANGLES: tuple[str, ...] = (
    "how-to",
    "myth-vs-fact",
    "behind-the-scenes",
    "case-example",
)


def generate_ideas(payload: IdeaInput, *, max_ideas: int = 4, min_relevance: float = 0.2) -> list[IdeaRecord]:
    """Generate deterministic idea records with scoring and deduplication."""

    logger = get_logger("lacroisette.skills.ideation")
    brief = payload.brief.strip()
    if not brief:
        raise ValidationError("brief must not be empty")

    logger.info(f"ideation_started max_ideas={max_ideas} min_relevance={min_relevance}")

    keywords = _extract_keywords(brief)
    context_terms = _extract_keywords(" ".join(hit.text for hit in payload.context_bundle.hits))

    candidates: list[IdeaRecord] = []
    for idx, pillar in enumerate(PILLARS):
        angle = ANGLES[idx % len(ANGLES)]
        funnel_stage = _infer_funnel_stage(pillar)
        score = _score_relevance(keywords, context_terms, pillar)
        title = _build_title(pillar, angle, keywords)
        rationale = _build_rationale(payload.brand, pillar, angle, score, payload.context_bundle.low_confidence)
        candidates.append(
            IdeaRecord(
                idea_id=f"idea_{idx+1}",
                title=title,
                content_pillar=pillar,
                post_angle=angle,
                funnel_stage=funnel_stage,
                relevance_score=score,
                rationale=rationale,
            )
        )

    deduped = _deduplicate_ideas(candidates)
    filtered = [idea for idea in deduped if idea.relevance_score >= min_relevance]

    logger.info(f"ideation_finished candidates={len(candidates)} deduped={len(deduped)} selected={len(filtered)}")
    return filtered[:max_ideas]


def _extract_keywords(text: str) -> set[str]:
    tokens = [token.lower() for token in re.findall(r"[A-Za-z0-9']+", text)]
    stopwords = {"the", "and", "for", "with", "that", "from", "this", "into", "your"}
    return {token for token in tokens if token not in stopwords and len(token) > 2}


def _score_relevance(brief_terms: set[str], context_terms: set[str], pillar: str) -> float:
    pillar_terms = {
        "education": {"guide", "tutorial", "how", "learn", "education"},
        "product": {"feature", "release", "product", "platform", "roadmap"},
        "community": {"community", "feedback", "story", "customer", "team"},
        "trust": {"proof", "quality", "process", "reliable", "audit"},
    }[pillar]

    overlap_brief = len(brief_terms.intersection(pillar_terms))
    overlap_context = len(context_terms.intersection(brief_terms))
    base = 0.18 + (0.12 * overlap_brief) + (0.05 * overlap_context)
    return round(min(base, 1.0), 3)


def _build_title(pillar: str, angle: str, keywords: set[str]) -> str:
    focus = sorted(keywords)[:2]
    focus_part = " & ".join(focus) if focus else "audience outcomes"
    return f"{pillar.title()} {angle}: {focus_part}"


def _infer_funnel_stage(pillar: str) -> str:
    mapping = {
        "education": "awareness",
        "product": "consideration",
        "community": "retention",
        "trust": "decision",
    }
    return mapping[pillar]


def _build_rationale(
    brand: BrandProfile,
    pillar: str,
    angle: str,
    relevance_score: float,
    context_low_confidence: bool,
) -> str:
    voice_hint = brand.voice_rules[0] if brand.voice_rules else "clear voice"
    confidence_hint = "context confidence is low" if context_low_confidence else "context confidence is acceptable"
    return (
        f"Uses {pillar} pillar via {angle} angle, aligns with voice rule '{voice_hint}', "
        f"and scored {relevance_score:.3f}; {confidence_hint}."
    )


def _deduplicate_ideas(ideas: list[IdeaRecord]) -> list[IdeaRecord]:
    seen: set[str] = set()
    deduped: list[IdeaRecord] = []
    for idea in ideas:
        key = f"{idea.content_pillar}|{idea.post_angle}|{idea.title.lower()}"
        if key in seen:
            continue
        seen.add(key)
        deduped.append(idea)
    return deduped
