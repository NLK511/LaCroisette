from __future__ import annotations

from pathlib import Path

from lacroisette.skills.document_ingestion import ingest_file
from lacroisette.skills.retrieval import InMemoryVectorStore, create_embedding_payload, retrieve_context_bundle


FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_ingestion_to_retrieval_flow_returns_context_bundle() -> None:
    doc, chunks = ingest_file(FIXTURE_DIR / "brief.json")
    store = InMemoryVectorStore()
    store.upsert_chunks(chunks)

    payload = create_embedding_payload("educational content tutorials", filters={"document_id": doc.document_id})
    bundle = retrieve_context_bundle(store, payload)

    assert bundle.hits
    assert bundle.low_confidence is False
    assert bundle.hits[0].document_id == doc.document_id
