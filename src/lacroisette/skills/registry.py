"""Registry for explicit skill lookup and invocation."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any

from lacroisette.core.logger import get_logger
from lacroisette.skills.contracts import Skill, SkillMetadata, SkillResult, new_run_id, utc_now_iso


@dataclass
class SkillRegistry:
    """In-memory skill registry keyed by skill name."""

    _skills: dict[str, Skill[Any, Any]]

    def __init__(self) -> None:
        self._skills = {}

    def register(self, skill: Skill[Any, Any]) -> None:
        """Register a skill by unique name."""

        if skill.name in self._skills:
            raise ValueError(f"Skill '{skill.name}' already registered")
        self._skills[skill.name] = skill

    def get(self, skill_name: str) -> Skill[Any, Any]:
        """Get a skill by name or raise explicit error."""

        if skill_name not in self._skills:
            raise KeyError(f"Skill '{skill_name}' is not registered")
        return self._skills[skill_name]

    def invoke(self, skill_name: str, payload: Any) -> SkillResult[Any]:
        """Invoke a registered skill with structured logs and timing metadata."""

        skill = self.get(skill_name)
        logger = get_logger(f"lacroisette.skills.{skill.name}")
        run_id = new_run_id()
        started_at = utc_now_iso()
        started = perf_counter()
        logger.info(f"skill_started run_id={run_id} version={skill.version}")

        try:
            result = skill.execute(payload)
            duration_ms = int((perf_counter() - started) * 1000)
            finished_at = utc_now_iso()

            metadata = SkillMetadata(
                run_id=run_id,
                started_at=started_at,
                finished_at=finished_at,
                duration_ms=duration_ms,
                skill_name=skill.name,
                skill_version=skill.version,
                dependency_artifacts=result.metadata.dependency_artifacts,
            )
            logger.info(
                f"skill_finished run_id={run_id} success={result.success} duration_ms={duration_ms}"
            )
            return SkillResult(
                success=result.success,
                data=result.data,
                warnings=result.warnings,
                errors=result.errors,
                metadata=metadata,
            )
        except Exception as exc:  # explicit failure envelope
            duration_ms = int((perf_counter() - started) * 1000)
            finished_at = utc_now_iso()
            logger.error(f"skill_failed run_id={run_id} error={exc}")
            return SkillResult(
                success=False,
                data=None,
                warnings=[],
                errors=[str(exc)],
                metadata=SkillMetadata(
                    run_id=run_id,
                    started_at=started_at,
                    finished_at=finished_at,
                    duration_ms=duration_ms,
                    skill_name=skill.name,
                    skill_version=skill.version,
                    dependency_artifacts=[],
                ),
            )
