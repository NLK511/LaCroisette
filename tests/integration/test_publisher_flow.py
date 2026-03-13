from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

from lacroisette.skills.brand_profile import parse_brand_profile_json
from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyInput, generate_copy_units
from lacroisette.skills.copy_refinement import RefinementInput, refine_copy
from lacroisette.skills.document_ingestion import ingest_file
from lacroisette.skills.ideation import IdeaInput, generate_ideas
from lacroisette.skills.platform_adaptation import adapt_copy_to_platform
from lacroisette.skills.publisher_adapters import MockPublisherAdapter
from lacroisette.skills.review_approval import apply_review_decision, create_review_task
from lacroisette.skills.retrieval import InMemoryVectorStore, create_embedding_payload, retrieve_context_bundle
from lacroisette.skills.scheduling import create_scheduler_job

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_approved_scheduled_package_publishes_with_mock_adapter() -> None:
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
    adapted = [adapt_copy_to_platform(refined, "linkedin")]
    package = assemble_content_package(
        source_copy=refined,
        adapted_items=adapted,
        metadata={"campaign": "q2"},
        provenance=ContentProvenance(idea_id=idea.idea_id, generation_path="flow", artifact_refs=[]),
    )
    task = create_review_task(package, "reviewer_1")
    approved = apply_review_decision(
        package,
        task,
        reviewer="reviewer_1",
        decision="approved",
        summary="Ready",
    ).package

    scheduled = (datetime.now(UTC) + timedelta(hours=2)).isoformat()
    job = create_scheduler_job(approved, scheduled_at_iso=scheduled, timezone="UTC")
    result = MockPublisherAdapter().publish_job(job)

    assert result.results
    assert result.results[0].success is True
