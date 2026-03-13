"""Operational hardening primitives for idempotency, redaction, and rate limiting."""

from __future__ import annotations

from dataclasses import dataclass
import time


@dataclass(frozen=True)
class DeadLetterRecord:
    """Dead-letter artifact for failed operations requiring follow-up."""

    scope: str
    reference_id: str
    reason: str
    created_at_unix: float


class IdempotencyStore:
    """In-memory idempotency store for deterministic workflow runs."""

    def __init__(self) -> None:
        self._store: dict[str, object] = {}

    def get(self, key: str) -> object | None:
        return self._store.get(key)

    def set(self, key: str, value: object) -> None:
        self._store[key] = value


class FixedWindowRateLimiter:
    """Deterministic fixed-window rate limiter."""

    def __init__(self, *, max_events: int, window_seconds: int) -> None:
        if max_events < 1:
            raise ValueError("max_events must be >= 1")
        if window_seconds < 1:
            raise ValueError("window_seconds must be >= 1")
        self.max_events = max_events
        self.window_seconds = window_seconds
        self._events: dict[str, list[float]] = {}

    def allow(self, key: str, now: float | None = None) -> bool:
        ts = now if now is not None else time.time()
        window_start = ts - self.window_seconds
        events = [item for item in self._events.get(key, []) if item >= window_start]
        if len(events) >= self.max_events:
            self._events[key] = events
            return False
        events.append(ts)
        self._events[key] = events
        return True


def redact_secrets(payload: dict[str, object]) -> dict[str, object]:
    """Redact likely secret fields for safer logs/artifacts."""

    redacted: dict[str, object] = {}
    secret_keywords = ("token", "secret", "password", "key")

    for key, value in payload.items():
        lowered = key.lower()
        if any(keyword in lowered for keyword in secret_keywords):
            redacted[key] = "***REDACTED***"
        else:
            redacted[key] = value
    return redacted
