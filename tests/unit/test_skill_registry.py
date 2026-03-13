from __future__ import annotations

import pytest

from lacroisette.skills.dummy import EchoInput, EchoSkill
from lacroisette.skills.registry import SkillRegistry


def test_skill_registry_register_get_and_invoke_success() -> None:
    registry = SkillRegistry()
    registry.register(EchoSkill())

    result = registry.invoke("echo_skill", EchoInput(text="hello"))

    assert result.success is True
    assert result.data is not None
    assert result.data.echoed_text == "hello"
    assert result.metadata.skill_name == "echo_skill"
    assert result.metadata.skill_version == "1.0.0"
    assert result.metadata.run_id


def test_skill_registry_duplicate_registration_rejected() -> None:
    registry = SkillRegistry()
    registry.register(EchoSkill())

    with pytest.raises(ValueError):
        registry.register(EchoSkill())


def test_skill_registry_unknown_skill_rejected() -> None:
    registry = SkillRegistry()

    with pytest.raises(KeyError):
        registry.get("missing")
