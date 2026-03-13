"""Deterministic moderation and escalation primitives."""

from __future__ import annotations

from dataclasses import dataclass
import re

from lacroisette.core.logger import get_logger


@dataclass(frozen=True)
class ModerationThresholds:
    """Configurable thresholds and policy switches for moderation actions."""

    flag_threshold: float = 0.35
    escalate_threshold: float = 0.65
    block_threshold: float = 0.85
    allow_sensitive_without_escalation: bool = False


@dataclass(frozen=True)
class ModerationSignal:
    """A scored moderation signal with machine-readable reason code."""

    code: str
    score: float
    reason: str


@dataclass(frozen=True)
class ModerationDecision:
    """Deterministic moderation outcome for a message."""

    message_id: str
    action: str
    allow_response: bool
    reason_codes: list[str]
    signals: list[ModerationSignal]


@dataclass(frozen=True)
class EscalationTicket:
    """Escalation artifact generated for manual review."""

    ticket_id: str
    message_id: str
    priority: str
    category: str
    reason_codes: list[str]
    summary: str
    recommended_action: str


@dataclass(frozen=True)
class ModerationOutput:
    """Combined moderation output with optional escalation artifact."""

    decision: ModerationDecision
    escalation_ticket: EscalationTicket | None


TOXICITY_TERMS = (
    "idiot",
    "stupid",
    "moron",
    "hate you",
    "shut up",
)
SPAM_TERMS = (
    "buy now",
    "click here",
    "limited offer",
    "free money",
    "subscribe now",
)
SENSITIVE_TERMS = (
    "self-harm",
    "suicide",
    "medical advice",
    "legal advice",
    "lawsuit",
    "privacy breach",
)
POLICY_TERMS = (
    "guaranteed return",
    "insider tip",
    "fake review",
    "impersonate",
    "copyright",
)


def moderate_message(
    message_id: str,
    text: str,
    thresholds: ModerationThresholds | None = None,
) -> ModerationOutput:
    """Run deterministic moderation checks and optionally produce escalation ticket."""

    if not message_id.strip():
        raise ValueError("message_id must not be empty")
    if not text.strip():
        raise ValueError("text must not be empty")

    cfg = thresholds or ModerationThresholds()
    _validate_thresholds(cfg)

    logger = get_logger("lacroisette.skills.moderation_escalation")
    logger.info(f"moderation_started message_id={message_id}")

    signals = [
        _score_toxicity(text),
        _score_spam(text),
        _score_sensitive(text),
        _score_policy(text),
    ]

    reason_codes = [signal.code for signal in signals if signal.score >= cfg.flag_threshold]
    highest_score = max(signal.score for signal in signals)

    action = "allow"
    allow_response = True

    if highest_score >= cfg.block_threshold:
        action = "block"
        allow_response = False
    elif highest_score >= cfg.escalate_threshold:
        action = "escalate"
        allow_response = False
    elif reason_codes:
        action = "flag"

    sensitive_hit = any(code == "sensitive_topic" for code in reason_codes)
    if sensitive_hit and not cfg.allow_sensitive_without_escalation and action in {"allow", "flag"}:
        action = "escalate"
        allow_response = False

    decision = ModerationDecision(
        message_id=message_id,
        action=action,
        allow_response=allow_response,
        reason_codes=reason_codes,
        signals=signals,
    )

    escalation_ticket = _build_escalation_ticket(decision, text) if action in {"escalate", "block"} else None
    logger.info(
        f"moderation_finished message_id={message_id} action={action} reason_codes={','.join(reason_codes) or 'none'}"
    )
    return ModerationOutput(decision=decision, escalation_ticket=escalation_ticket)


def _validate_thresholds(thresholds: ModerationThresholds) -> None:
    if not 0 <= thresholds.flag_threshold <= 1:
        raise ValueError("flag_threshold must be between 0 and 1")
    if not 0 <= thresholds.escalate_threshold <= 1:
        raise ValueError("escalate_threshold must be between 0 and 1")
    if not 0 <= thresholds.block_threshold <= 1:
        raise ValueError("block_threshold must be between 0 and 1")
    if not (thresholds.flag_threshold <= thresholds.escalate_threshold <= thresholds.block_threshold):
        raise ValueError("thresholds must satisfy flag <= escalate <= block")


def _score_toxicity(text: str) -> ModerationSignal:
    score = _keyword_density_score(text, TOXICITY_TERMS, cap=0.95)
    if _all_caps_ratio(text) > 0.7 and len(re.findall(r"[A-Za-z]", text)) >= 12:
        score = min(1.0, score + 0.2)
    return ModerationSignal(code="toxicity", score=score, reason="Detected abusive language patterns")


def _score_spam(text: str) -> ModerationSignal:
    base = _keyword_density_score(text, SPAM_TERMS, cap=0.95)
    url_count = len(re.findall(r"https?://\S+", text))
    repeated_punct = 1 if re.search(r"([!?])\1{2,}", text) else 0
    bonus = min(0.3, (url_count * 0.1) + (repeated_punct * 0.1))
    return ModerationSignal(
        code="spam",
        score=min(1.0, base + bonus),
        reason="Detected promotional or repetitive spam-like markers",
    )


def _score_sensitive(text: str) -> ModerationSignal:
    score = _keyword_density_score(text, SENSITIVE_TERMS, cap=1.0)
    return ModerationSignal(code="sensitive_topic", score=score, reason="Detected sensitive or crisis-related topic")


def _score_policy(text: str) -> ModerationSignal:
    score = _keyword_density_score(text, POLICY_TERMS, cap=1.0)
    return ModerationSignal(code="policy_risk", score=score, reason="Detected legal or policy compliance risk terms")


def _keyword_density_score(text: str, keywords: tuple[str, ...], cap: float) -> float:
    lowered = text.lower()
    hits = sum(1 for keyword in keywords if keyword in lowered)
    if hits == 0:
        return 0.0
    token_count = max(1, len(re.findall(r"[A-Za-z0-9']+", lowered)))
    density = min(1.0, (hits / token_count) * 8)
    return min(cap, round(density + min(0.3, hits * 0.08), 3))


def _all_caps_ratio(text: str) -> float:
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return 0.0
    caps = [ch for ch in letters if ch.isupper()]
    return len(caps) / len(letters)


def _build_escalation_ticket(decision: ModerationDecision, text: str) -> EscalationTicket:
    category = "moderation_policy"
    priority = "high" if decision.action == "block" else "medium"
    recommended_action = "manual_review_and_hold_response"
    summary = text.strip().replace("\n", " ")[:200]
    reason_fragment = "-".join(decision.reason_codes) or "unknown"
    ticket_id = f"esc-{decision.message_id}-{reason_fragment[:48]}"

    return EscalationTicket(
        ticket_id=ticket_id,
        message_id=decision.message_id,
        priority=priority,
        category=category,
        reason_codes=decision.reason_codes,
        summary=summary,
        recommended_action=recommended_action,
    )
