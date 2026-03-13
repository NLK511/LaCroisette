"""Shared application error classes with explicit failure categories."""


class LaCroisetteError(Exception):
    """Base class for all domain-specific errors."""


class ConfigurationError(LaCroisetteError):
    """Raised when application configuration is missing or invalid."""


class ValidationError(LaCroisetteError):
    """Raised when input or output schema validation fails."""
