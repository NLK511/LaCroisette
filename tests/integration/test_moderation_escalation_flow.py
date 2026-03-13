from lacroisette.skills.community_reply import InboundMessage, build_reply_package
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.moderation_escalation import moderate_message
from lacroisette.skills.retrieval import ContextBundle


def test_community_message_moderation_creates_escalation_artifact() -> None:
    inbound = InboundMessage(
        message_id="cmt-99",
        author="alex",
        text="This is fraud and I want legal advice now.",
    )
    brand = BrandProfile(
        brand_name="Acme",
        voice_rules=["Be clear"],
        forbidden_phrases=["guaranteed"],
        preferred_cta_patterns=["Learn more"],
    )
    reply_package = build_reply_package(inbound=inbound, brand=brand, context_bundle=ContextBundle(query=inbound.text, hits=[], low_confidence=True, warnings=[]))

    moderation = moderate_message(message_id=inbound.message_id, text=inbound.text)

    assert reply_package.escalate is True
    assert moderation.decision.action in {"escalate", "block"}
    assert moderation.escalation_ticket is not None
    assert moderation.escalation_ticket.message_id == inbound.message_id
