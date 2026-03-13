from __future__ import annotations

from pathlib import Path

from lacroisette.skills.brand_profile import parse_brand_profile_json
from lacroisette.skills.community_reply import InboundMessage, build_reply_package
from lacroisette.skills.document_ingestion import ingest_file
from lacroisette.skills.retrieval import InMemoryVectorStore, create_embedding_payload, retrieve_context_bundle

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_inbound_to_reply_package_flow_uses_context() -> None:
    brand = parse_brand_profile_json(
        '{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}'
    )
    doc, chunks = ingest_file(FIXTURE_DIR / "faq.txt")
    store = InMemoryVectorStore()
    store.upsert_chunks(chunks)
    bundle = retrieve_context_bundle(
        store,
        create_embedding_payload("what is lacroisette", filters={"document_id": doc.document_id}),
    )

    inbound = InboundMessage(message_id="m-flow", text="What is LaCroisette?", author="alex")
    pkg = build_reply_package(inbound, brand, bundle)

    assert pkg.intent == "information_request"
    assert pkg.draft_reply
    assert pkg.escalate is False
