from __future__ import annotations

from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.community_reply import InboundMessage, build_reply_package
from lacroisette.skills.retrieval import ContextBundle


def _brand() -> BrandProfile:
    return BrandProfile(
        brand_name="LaCroisette",
        voice_rules=["Be clear"],
        forbidden_phrases=["guaranteed returns"],
        preferred_cta_patterns=["Learn more"],
    )


def test_build_reply_package_classifies_and_drafts_question() -> None:
    inbound = InboundMessage(message_id="m1", text="How does this work?", author="sam")
    bundle = ContextBundle(query="q", hits=[], low_confidence=False, warnings=[])

    pkg = build_reply_package(inbound, _brand(), bundle)

    assert pkg.category == "question"
    assert pkg.intent == "information_request"
    assert pkg.draft_reply
    assert pkg.escalate is False


def test_build_reply_package_escalates_sensitive_case() -> None:
    inbound = InboundMessage(message_id="m2", text="This is a legal and privacy issue", author="lee")
    bundle = ContextBundle(query="q", hits=[], low_confidence=True, warnings=["No relevant chunks found"])

    pkg = build_reply_package(inbound, _brand(), bundle)

    assert pkg.escalate is True
    assert pkg.escalation_reason == "sensitive_or_legal_risk"


def test_build_reply_package_tone_check_respects_forbidden_phrases() -> None:
    brand = BrandProfile(
        brand_name="LaCroisette",
        voice_rules=["Be clear"],
        forbidden_phrases=["we guarantee"],
        preferred_cta_patterns=["Learn more"],
    )
    inbound = InboundMessage(message_id="m3", text="Thanks great update", author="sam")
    bundle = ContextBundle(query="q", hits=[], low_confidence=False, warnings=[])

    pkg = build_reply_package(inbound, brand, bundle)

    assert pkg.tone_ok is True
