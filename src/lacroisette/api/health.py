"""Healthcheck API primitive."""

from __future__ import annotations

from dataclasses import asdict

from lacroisette.core.config import AppConfig
from lacroisette.core.schemas import HealthcheckResponse


def healthcheck(config: AppConfig) -> dict[str, str | bool]:
    """Return a serializable healthcheck payload."""

    response = HealthcheckResponse(
        success=True,
        service=config.app_name,
        environment=config.environment,
    )
    return asdict(response)
