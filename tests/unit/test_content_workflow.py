from pathlib import Path

from lacroisette.workflows.examples import run_content_example_workflow


FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_run_content_example_workflow_improves_or_preserves_validation_score() -> None:
    result = run_content_example_workflow(
        brand_profile_json='{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}',
        brief_file_path=str(FIXTURE_DIR / "brief.json"),
        query="educational campaign tutorials",
        brief_prompt="Create educational campaign ideas for this quarter",
        platforms=["linkedin", "x"],
        metadata={"campaign": "q2"},
    )

    assert result.status == "success"
    before = result.outputs["validate_before_refine"]
    after = result.outputs["validate_after_refine"]
    package = result.outputs["adapt_and_package"]

    assert after.score >= before.score
    assert package.review_state == "draft"
    assert "linkedin" in package.adapted_copy


def test_run_content_example_workflow_records_intermediate_artifacts() -> None:
    result = run_content_example_workflow(
        brand_profile_json='{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}',
        brief_file_path=str(FIXTURE_DIR / "brief.json"),
        query="educational campaign tutorials",
        brief_prompt="Create educational campaign ideas",
        platforms=["linkedin"],
        metadata={"campaign": "test"},
    )

    assert result.status == "success"
    assert result.checkpoints
    assert "generate_idea" in result.outputs
    assert "refine_copy" in result.outputs
