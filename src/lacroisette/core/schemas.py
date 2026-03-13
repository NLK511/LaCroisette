"""Base schema objects used across layers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HealthcheckResponse:
    """Output schema for healthcheck endpoint."""

    success: bool
    service: str
    environment: str
