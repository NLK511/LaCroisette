from lacroisette.workflows.examples import run_community_example_workflow


BRAND_JSON = '{"brand_name":"LaCroisette","voice_rules":["Be clear"],"forbidden_phrases":["guaranteed returns"],"preferred_cta_patterns":["Learn more"]}'


def test_community_workflow_returns_reply_for_safe_inbound() -> None:
    result = run_community_example_workflow(
        brand_profile_json=BRAND_JSON,
        message_id="msg-safe-1",
        author="alex",
        inbound_text="How can I learn more about your tutorial roadmap?",
        context_texts=["Our tutorial roadmap ships every Thursday with new examples."],
    )

    assert result.status == "success"
    outcome = result.outputs["produce_outcome"]
    assert outcome["mode"] == "reply"
    assert outcome["reply_package"] is not None
    assert outcome["escalation_ticket"] is None


def test_community_workflow_escalates_risky_inbound() -> None:
    result = run_community_example_workflow(
        brand_profile_json=BRAND_JSON,
        message_id="msg-risk-1",
        author="pat",
        inbound_text="This is fraud and I need legal advice now.",
        context_texts=[],
    )

    assert result.status == "success"
    outcome = result.outputs["produce_outcome"]
    assert outcome["mode"] == "escalation"
    assert outcome["escalation_ticket"] is not None
