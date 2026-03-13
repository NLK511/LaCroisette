"""Deterministic text normalization primitives."""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class TextMetrics:
    """Basic deterministic metrics for normalized text."""

    char_count: int
    word_count: int
    sentence_count: int
    avg_word_length: float


@dataclass(frozen=True)
class EntityHit:
    """Simple extracted entity hit."""

    entity_type: str
    value: str


def cleanup_formatting(text: str) -> str:
    """Collapse whitespace and normalize newlines."""

    normalized_newlines = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"\s+", " ", line).strip() for line in normalized_newlines.split("\n")]
    compact_lines = [line for line in lines if line]
    return "\n".join(compact_lines)


def normalize_text(text: str) -> str:
    """Lower-noise normalization for downstream parsing and metrics."""

    cleaned = cleanup_formatting(text)
    return cleaned.strip()


def split_sentences(text: str) -> list[str]:
    """Deterministically split text into sentence-like segments."""

    normalized = normalize_text(text)
    if not normalized:
        return []

    parts = re.split(r"(?<=[.!?])\s+", normalized)
    return [part.strip() for part in parts if part.strip()]


def text_metrics(text: str) -> TextMetrics:
    """Compute deterministic text metrics."""

    normalized = normalize_text(text)
    words = re.findall(r"[A-Za-z0-9']+", normalized)
    sentences = split_sentences(normalized)
    avg_word_length = 0.0
    if words:
        avg_word_length = round(sum(len(w) for w in words) / len(words), 2)

    return TextMetrics(
        char_count=len(normalized),
        word_count=len(words),
        sentence_count=len(sentences),
        avg_word_length=avg_word_length,
    )


def detect_language(text: str) -> str:
    """Very small deterministic language heuristic (en/es/fr)."""

    normalized = normalize_text(text).lower()
    if not normalized:
        return "unknown"

    spanish_markers = [" el ", " la ", " de ", " y ", " que ", "¿", "¡"]
    french_markers = [" le ", " la ", " de ", " et ", " que ", "bonjour", "merci"]

    padded = f" {normalized} "
    es_score = sum(marker in padded for marker in spanish_markers)
    fr_score = sum(marker in padded for marker in french_markers)

    if es_score == 0 and fr_score == 0:
        return "en"
    if es_score > fr_score:
        return "es"
    if fr_score > es_score:
        return "fr"
    return "en"


def extract_basic_entities(text: str) -> list[EntityHit]:
    """Extract simple deterministic entities: mentions, hashtags, urls."""

    normalized = normalize_text(text)
    entities: list[EntityHit] = []

    for mention in re.findall(r"@[A-Za-z0-9_]+", normalized):
        entities.append(EntityHit(entity_type="mention", value=mention))
    for hashtag in re.findall(r"#[A-Za-z0-9_]+", normalized):
        entities.append(EntityHit(entity_type="hashtag", value=hashtag))
    for url in re.findall(r"https?://[^\s]+", normalized):
        entities.append(EntityHit(entity_type="url", value=url))

    return entities
