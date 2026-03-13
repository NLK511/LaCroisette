from __future__ import annotations

from pathlib import Path

from lacroisette.skills.brand_profile import parse_brand_profile_json
from lacroisette.skills.document_ingestion import ingest_file
from lacroisette.skills.ideation import IdeaInput, generate_ideas
from lacroisette.skills.retrieval import InMemoryVectorStore, create_embedding_payload, retrieve_context_bundle


FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_brief_context_to_idea_flow_generates_rationalized_ideas() -> None:
    brand = parse_brand_profile_json(
        '{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["hype"],"preferred_cta_patterns":["Learn more"]}'
    )
    doc, chunks = ingest_file(FIXTURE_DIR / "brief.json")
    store = InMemoryVectorStore()
    store.upsert_chunks(chunks)
    bundle = retrieve_context_bundle(
        store,
        create_embedding_payload("educational tutorials", filters={"document_id": doc.document_id}),
    )

    ideas = generate_ideas(
        IdeaInput(
            brief="Create tutorial-driven campaign ideas for product education and trust.",
            brand=brand,
            context_bundle=bundle,
        )
    )

    assert ideas
    assert all("aligns with voice rule" in idea.rationale for idea in ideas)
