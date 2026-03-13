"""Application configuration primitives."""

from __future__ import annotations

from dataclasses import dataclass
import os

from lacroisette.core.errors import ConfigurationError


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration for the service."""

    app_name: str
    environment: str
    log_level: str


def load_config() -> AppConfig:
    """Load config from environment variables with strict validation."""

    app_name = os.getenv("LACROISSETTE_APP_NAME", "lacroisette")
    environment = os.getenv("LACROISSETTE_ENV", "dev")
    log_level = os.getenv("LACROISSETTE_LOG_LEVEL", "INFO").upper()

    valid_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
    if log_level not in valid_log_levels:
        raise ConfigurationError(
            f"Invalid log level '{log_level}'. Expected one of {sorted(valid_log_levels)}"
        )

    return AppConfig(app_name=app_name, environment=environment, log_level=log_level)
