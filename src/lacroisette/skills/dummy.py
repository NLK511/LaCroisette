"""Example deterministic skills for registry validation."""

from __future__ import annotations

from dataclasses import dataclass

from lacroisette.core.errors import ValidationError
from lacroisette.skills.contracts import Skill, SkillMetadata, SkillResult, new_run_id, utc_now_iso


@dataclass(frozen=True)
class EchoInput:
    """Input schema for echo skill."""

    text: str


@dataclass(frozen=True)
class EchoOutput:
    """Output schema for echo skill."""

    echoed_text: str


class EchoSkill(Skill[EchoInput, EchoOutput]):
    """Simple deterministic example skill."""

    name = "echo_skill"
    version = "1.0.0"
    description = "Echo input text for deterministic contract testing"
    input_schema = "EchoInput"
    output_schema = "EchoOutput"

    def execute(self, payload: EchoInput) -> SkillResult[EchoOutput]:
        if not payload.text.strip():
            raise ValidationError("text must not be empty")

        now = utc_now_iso()
        metadata = SkillMetadata(
            run_id=new_run_id(),
            started_at=now,
            finished_at=now,
            duration_ms=0,
            skill_name=self.name,
            skill_version=self.version,
            dependency_artifacts=[],
        )
        return SkillResult(
            success=True,
            data=EchoOutput(echoed_text=payload.text),
            warnings=[],
            errors=[],
            metadata=metadata,
        )
