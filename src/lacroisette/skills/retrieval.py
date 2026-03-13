"""Deterministic retrieval primitives and vector store abstraction."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
import re

from lacroisette.core.errors import ValidationError
from lacroisette.core.logger import get_logger
from lacroisette.skills.document_ingestion import ChunkRecord


@dataclass(frozen=True)
class EmbeddingPayload:
    """Normalized retrieval payload for a query."""

    query: str
    normalized_query: str
    query_tokens: tuple[str, ...]
    filters: dict[str, str]


@dataclass(frozen=True)
class ChunkSearchResult:
    """Ranked chunk hit for retrieval."""

    chunk_id: str
    document_id: str
    score: float
    text: str


@dataclass(frozen=True)
class ContextBundle:
    """Assembled context bundle for downstream skills."""

    query: str
    hits: list[ChunkSearchResult]
    low_confidence: bool
    warnings: list[str]


class VectorStore(Protocol):
    """Vector store interface for chunk indexing and retrieval."""

    def upsert_chunks(self, chunks: list[ChunkRecord]) -> None:
        """Persist or refresh indexed chunks."""

    def search(self, payload: EmbeddingPayload, *, top_k: int) -> list[ChunkSearchResult]:
        """Return ranked chunk hits for query payload."""


class InMemoryVectorStore(VectorStore):
    """Deterministic in-memory vector store using token overlap scoring."""

    def __init__(self) -> None:
        self._chunks: dict[str, ChunkRecord] = {}
        self._tokens: dict[str, set[str]] = {}

    def upsert_chunks(self, chunks: list[ChunkRecord]) -> None:
        for chunk in chunks:
            self._chunks[chunk.chunk_id] = chunk
            self._tokens[chunk.chunk_id] = set(_tokenize(chunk.text))

    def search(self, payload: EmbeddingPayload, *, top_k: int) -> list[ChunkSearchResult]:
        filtered_doc = payload.filters.get("document_id")
        scored: list[ChunkSearchResult] = []

        for chunk_id, chunk in self._chunks.items():
            if filtered_doc and chunk.document_id != filtered_doc:
                continue

            score = _jaccard_similarity(payload.query_tokens, self._tokens[chunk_id])
            if score <= 0:
                continue
            scored.append(
                ChunkSearchResult(
                    chunk_id=chunk.chunk_id,
                    document_id=chunk.document_id,
                    score=round(score, 4),
                    text=chunk.text,
                )
            )

        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]


def create_embedding_payload(query: str, *, filters: dict[str, str] | None = None) -> EmbeddingPayload:
    """Create deterministic query embedding payload."""

    normalized = query.strip()
    if not normalized:
        raise ValidationError("query must not be empty")

    return EmbeddingPayload(
        query=query,
        normalized_query=normalized,
        query_tokens=tuple(_tokenize(normalized)),
        filters=filters or {},
    )


def retrieve_context_bundle(
    store: VectorStore,
    payload: EmbeddingPayload,
    *,
    top_k: int = 3,
    min_score: float = 0.12,
) -> ContextBundle:
    """Retrieve and assemble a context bundle with confidence signaling."""

    logger = get_logger("lacroisette.skills.retrieval")
    logger.info(f"retrieval_started query='{payload.normalized_query}' top_k={top_k}")

    hits = store.search(payload, top_k=top_k)
    filtered_hits = [hit for hit in hits if hit.score >= min_score]

    warnings: list[str] = []
    if not filtered_hits:
        warnings.append("No relevant chunks found")
        logger.info("retrieval_low_confidence reason=no_hits")
        return ContextBundle(
            query=payload.query,
            hits=[],
            low_confidence=True,
            warnings=warnings,
        )

    avg_score = sum(hit.score for hit in filtered_hits) / len(filtered_hits)
    low_confidence = avg_score < 0.2
    if low_confidence:
        warnings.append("Context relevance is low-confidence")
        logger.info(f"retrieval_low_confidence reason=avg_score avg_score={avg_score:.3f}")

    logger.info(
        f"retrieval_finished hits={len(filtered_hits)} avg_score={avg_score:.3f} low_confidence={low_confidence}"
    )
    return ContextBundle(
        query=payload.query,
        hits=filtered_hits,
        low_confidence=low_confidence,
        warnings=warnings,
    )


def _tokenize(text: str) -> list[str]:
    return [token.lower() for token in re.findall(r"[A-Za-z0-9']+", text)]


def _jaccard_similarity(query_tokens: tuple[str, ...], chunk_tokens: set[str]) -> float:
    query_set = set(query_tokens)
    if not query_set or not chunk_tokens:
        return 0.0
    intersection = len(query_set.intersection(chunk_tokens))
    union = len(query_set.union(chunk_tokens))
    return intersection / union
