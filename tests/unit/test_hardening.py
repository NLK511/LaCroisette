from lacroisette.core.hardening import FixedWindowRateLimiter, IdempotencyStore, redact_secrets


def test_redact_secrets_masks_sensitive_keys() -> None:
    payload = {"api_key": "secret", "username": "alice", "password": "p@ss"}
    redacted = redact_secrets(payload)

    assert redacted["api_key"] == "***REDACTED***"
    assert redacted["password"] == "***REDACTED***"
    assert redacted["username"] == "alice"


def test_idempotency_store_roundtrip() -> None:
    store = IdempotencyStore()
    store.set("k", {"ok": True})

    assert store.get("k") == {"ok": True}


def test_fixed_window_rate_limiter_enforces_limit() -> None:
    limiter = FixedWindowRateLimiter(max_events=2, window_seconds=60)

    assert limiter.allow("a", now=1.0) is True
    assert limiter.allow("a", now=2.0) is True
    assert limiter.allow("a", now=3.0) is False
    assert limiter.allow("a", now=70.0) is True
