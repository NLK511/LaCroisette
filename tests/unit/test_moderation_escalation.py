from lacroisette.skills.moderation_escalation import ModerationThresholds, moderate_message


def test_moderate_message_allows_safe_text() -> None:
    output = moderate_message(message_id="m1", text="Thanks for the helpful update today.")

    assert output.decision.action == "allow"
    assert output.decision.allow_response is True
    assert output.decision.reason_codes == []
    assert output.escalation_ticket is None


def test_moderate_message_flags_spam() -> None:
    output = moderate_message(
        message_id="m2",
        text="Buy now! Click here! Limited offer!! https://spam.example",
    )

    assert output.decision.action in {"flag", "escalate", "block"}
    assert "spam" in output.decision.reason_codes


def test_moderate_message_escalates_sensitive_topic_by_policy() -> None:
    output = moderate_message(
        message_id="m3",
        text="I need medical advice and this feels like a privacy breach.",
    )

    assert output.decision.action in {"escalate", "block"}
    assert output.decision.allow_response is False
    assert output.escalation_ticket is not None
    assert "sensitive_topic" in output.decision.reason_codes


def test_moderate_message_honors_custom_thresholds() -> None:
    output = moderate_message(
        message_id="m4",
        text="You are an idiot.",
        thresholds=ModerationThresholds(flag_threshold=0.2, escalate_threshold=0.3, block_threshold=0.4),
    )

    assert output.decision.action in {"escalate", "block"}
    assert output.escalation_ticket is not None


def test_invalid_threshold_order_raises() -> None:
    try:
        moderate_message(
            message_id="m5",
            text="hello",
            thresholds=ModerationThresholds(flag_threshold=0.5, escalate_threshold=0.4, block_threshold=0.9),
        )
    except ValueError as exc:
        assert "flag <= escalate <= block" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
