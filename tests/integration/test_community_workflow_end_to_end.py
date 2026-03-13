from lacroisette.workflows.examples import run_community_example_workflow


BRAND_JSON = '{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}'


def test_inbound_to_reply_or_escalation_workflow_outputs_human_reviewable_artifacts() -> None:
    safe_run = run_community_example_workflow(
        brand_profile_json=BRAND_JSON,
        message_id="safe-100",
        author="sam",
        inbound_text="What is the best way to start with your onboarding docs?",
        context_texts=["Start with the onboarding guide and then tutorials."],
    )
    risky_run = run_community_example_workflow(
        brand_profile_json=BRAND_JSON,
        message_id="risk-200",
        author="riley",
        inbound_text="I want legal advice because this is fraud.",
        context_texts=["Support can help with account details."],
    )

    assert safe_run.status == "success"
    assert risky_run.status == "success"

    safe_outcome = safe_run.outputs["produce_outcome"]
    risky_outcome = risky_run.outputs["produce_outcome"]

    assert safe_outcome["mode"] == "reply"
    assert safe_outcome["reply_package"] is not None
    assert risky_outcome["mode"] == "escalation"
    assert risky_outcome["escalation_ticket"] is not None
    assert safe_run.checkpoints and risky_run.checkpoints
