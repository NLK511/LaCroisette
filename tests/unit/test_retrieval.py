from __future__ import annotations

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.document_ingestion import ingest_document
from lacroisette.skills.retrieval import (
    InMemoryVectorStore,
    create_embedding_payload,
    retrieve_context_bundle,
)


def test_retrieve_context_bundle_returns_relevant_hits() -> None:
    _, chunks = ingest_document(
        "guide.txt",
        "Deterministic skills and explicit workflows improve reliability and observability.",
    )
    store = InMemoryVectorStore()
    store.upsert_chunks(chunks)

    payload = create_embedding_payload("deterministic workflows")
    bundle = retrieve_context_bundle(store, payload)

    assert len(bundle.hits) >= 1
    assert bundle.hits[0].score > 0
    assert bundle.low_confidence is False


def test_retrieve_context_bundle_applies_document_filter() -> None:
    doc_a, chunks_a = ingest_document("a.txt", "alpha roadmap and launch timeline")
    _, chunks_b = ingest_document("b.txt", "beta pipeline and support handbook")
    store = InMemoryVectorStore()
    store.upsert_chunks(chunks_a + chunks_b)

    payload = create_embedding_payload("launch timeline", filters={"document_id": doc_a.document_id})
    bundle = retrieve_context_bundle(store, payload)

    assert bundle.hits
    assert all(hit.document_id == doc_a.document_id for hit in bundle.hits)


def test_create_embedding_payload_rejects_empty_query() -> None:
    with pytest.raises(ValidationError, match="query must not be empty"):
        create_embedding_payload("   ")


def test_retrieve_context_bundle_low_confidence_when_no_hits() -> None:
    _, chunks = ingest_document("a.txt", "modular social media management")
    store = InMemoryVectorStore()
    store.upsert_chunks(chunks)

    payload = create_embedding_payload("quantum chromodynamics")
    bundle = retrieve_context_bundle(store, payload)

    assert bundle.hits == []
    assert bundle.low_confidence is True
    assert bundle.warnings == ["No relevant chunks found"]
