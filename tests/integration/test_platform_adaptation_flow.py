from __future__ import annotations

from pathlib import Path

from lacroisette.skills.brand_profile import parse_brand_profile_json
from lacroisette.skills.copy_generation import CopyInput, generate_copy_units
from lacroisette.skills.copy_refinement import RefinementInput, refine_copy
from lacroisette.skills.document_ingestion import ingest_file
from lacroisette.skills.ideation import IdeaInput, generate_ideas
from lacroisette.skills.platform_adaptation import adapt_copy_to_platform
from lacroisette.skills.retrieval import InMemoryVectorStore, create_embedding_payload, retrieve_context_bundle

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_copy_to_platform_adaptation_flow_returns_platform_copy() -> None:
    brand = parse_brand_profile_json(
        '{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}'
    )
    doc, chunks = ingest_file(FIXTURE_DIR / "brief.json")
    store = InMemoryVectorStore()
    store.upsert_chunks(chunks)
    bundle = retrieve_context_bundle(
        store,
        create_embedding_payload("educational tutorials", filters={"document_id": doc.document_id}),
    )

    idea = generate_ideas(IdeaInput(brief="Create educational campaign ideas.", brand=brand, context_bundle=bundle))[0]
    generated = generate_copy_units(CopyInput(idea=idea, brand=brand))
    refined = refine_copy(RefinementInput(copy=generated, brand=brand)).copy

    adapted = adapt_copy_to_platform(refined, "linkedin")

    assert adapted.platform == "linkedin"
    assert adapted.caption
    assert adapted.rationale
