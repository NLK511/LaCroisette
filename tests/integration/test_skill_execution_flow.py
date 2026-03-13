from __future__ import annotations

from lacroisette.skills.dummy import EchoInput, EchoSkill
from lacroisette.skills.registry import SkillRegistry


def test_skill_execution_failure_is_normalized() -> None:
    registry = SkillRegistry()
    registry.register(EchoSkill())

    result = registry.invoke("echo_skill", EchoInput(text="   "))

    assert result.success is False
    assert result.data is None
    assert result.errors == ["text must not be empty"]
    assert result.metadata.skill_name == "echo_skill"
    assert result.metadata.duration_ms >= 0
