from pathlib import Path

from lacroisette.workflows.examples import run_content_example_workflow


FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_brief_to_content_package_workflow_end_to_end() -> None:
    run = run_content_example_workflow(
        brand_profile_json='{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}',
        brief_file_path=str(FIXTURE_DIR / "brief.json"),
        query="educational tutorials",
        brief_prompt="Create educational campaign ideas",
        platforms=["linkedin", "x", "instagram"],
        metadata={"campaign": "q2-education", "owner": "marketing"},
    )

    assert run.status == "success"
    package = run.outputs["adapt_and_package"]
    assert package.metadata["campaign"] == "q2-education"
    assert set(package.adapted_copy.keys()) == {"linkedin", "x", "instagram"}

    before = run.outputs["validate_before_refine"]
    after = run.outputs["validate_after_refine"]
    assert after.score >= before.score
    assert run.checkpoints["adapt_and_package"].review_state == "draft"
