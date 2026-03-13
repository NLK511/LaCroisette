from __future__ import annotations

from lacroisette.api.health import healthcheck
from lacroisette.core.config import AppConfig


def test_healthcheck_returns_expected_payload() -> None:
    payload = healthcheck(AppConfig(app_name="svc", environment="test", log_level="INFO"))

    assert payload == {"success": True, "service": "svc", "environment": "test"}
