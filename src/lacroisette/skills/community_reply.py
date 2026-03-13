"""Deterministic community reply primitives."""

from __future__ import annotations

from dataclasses import dataclass
import re

from lacroisette.core.logger import get_logger
from lacroisette.skills.brand_profile import BrandProfile
from lacroisette.skills.retrieval import ContextBundle


@dataclass(frozen=True)
class InboundMessage:
    """Inbound community message input."""

    message_id: str
    text: str
    author: str


@dataclass(frozen=True)
class ReplyPackage:
    """Drafted reply package with escalation signal."""

    message_id: str
    category: str
    intent: str
    draft_reply: str
    tone_ok: bool
    escalate: bool
    escalation_reason: str | None


def build_reply_package(
    inbound: InboundMessage,
    brand: BrandProfile,
    context_bundle: ContextBundle,
) -> ReplyPackage:
    """Classify inbound, draft reply, run tone checks, and apply escalation policy."""

    logger = get_logger("lacroisette.skills.community_reply")
    logger.info(f"community_reply_started message_id={inbound.message_id}")

    category = _classify_inbound(inbound.text)
    intent = _detect_intent(inbound.text)
    draft = _draft_reply(inbound, brand, context_bundle, intent)
    tone_ok = _tone_check(draft, brand)
    escalate, reason = _escalation_check(inbound.text, category)

    logger.info(
        f"community_reply_finished message_id={inbound.message_id} category={category} intent={intent} escalate={escalate}"
    )
    return ReplyPackage(
        message_id=inbound.message_id,
        category=category,
        intent=intent,
        draft_reply=draft,
        tone_ok=tone_ok,
        escalate=escalate,
        escalation_reason=reason,
    )


def _classify_inbound(text: str) -> str:
    lowered = text.lower()
    if "?" in text:
        return "question"
    if any(word in lowered for word in ["broken", "issue", "bug", "error", "not working"]):
        return "support"
    if any(word in lowered for word in ["love", "great", "thanks", "awesome"]):
        return "praise"
    return "general"


def _detect_intent(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ["how", "what", "when", "where", "why"]):
        return "information_request"
    if any(word in lowered for word in ["fix", "help", "support", "broken"]):
        return "support_request"
    if any(word in lowered for word in ["thanks", "love", "great"]):
        return "positive_feedback"
    return "general_engagement"


def _draft_reply(inbound: InboundMessage, brand: BrandProfile, context_bundle: ContextBundle, intent: str) -> str:
    voice = brand.voice_rules[0] if brand.voice_rules else "Be clear"
    context_hint = context_bundle.hits[0].text[:80] if context_bundle.hits else "we're here to help"

    if intent == "information_request":
        return f"Thanks {inbound.author}! {voice}. Here's a quick answer: {context_hint}."
    if intent == "support_request":
        return f"Thanks {inbound.author} — sorry you hit this issue. {context_hint}."
    if intent == "positive_feedback":
        return f"Thanks {inbound.author}! We appreciate the support and are glad it helped."
    return f"Thanks {inbound.author}! We appreciate your message and will keep sharing updates."


def _tone_check(reply: str, brand: BrandProfile) -> bool:
    lowered = reply.lower()
    for phrase in brand.forbidden_phrases:
        if phrase.strip() and phrase.lower() in lowered:
            return False
    if len(re.findall(r"[A-Za-z0-9']+", reply)) > 60:
        return False
    return True


def _escalation_check(text: str, category: str) -> tuple[bool, str | None]:
    lowered = text.lower()
    risky = ["legal", "lawsuit", "refund", "fraud", "security", "privacy", "threat"]
    if any(word in lowered for word in risky):
        return True, "sensitive_or_legal_risk"
    if category == "support" and any(word in lowered for word in ["angry", "furious", "cancel"]):
        return True, "high_risk_support_case"
    return False, None
