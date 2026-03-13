from __future__ import annotations

import pytest

from lacroisette.core.config import load_config
from lacroisette.core.errors import ConfigurationError


def test_load_config_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LACROISSETTE_APP_NAME", raising=False)
    monkeypatch.delenv("LACROISSETTE_ENV", raising=False)
    monkeypatch.delenv("LACROISSETTE_LOG_LEVEL", raising=False)

    config = load_config()

    assert config.app_name == "lacroisette"
    assert config.environment == "dev"
    assert config.log_level == "INFO"


def test_load_config_rejects_invalid_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LACROISSETTE_LOG_LEVEL", "LOUD")

    with pytest.raises(ConfigurationError):
        load_config()
