"""Typed skill contracts and execution result envelopes."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Generic, TypeVar
import uuid

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")


@dataclass(frozen=True)
class SkillMetadata:
    """Execution metadata for observability and auditing."""

    run_id: str
    started_at: str
    finished_at: str
    duration_ms: int
    skill_name: str
    skill_version: str
    dependency_artifacts: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class SkillResult(Generic[OutputT]):
    """Standardized result envelope returned by skills."""

    success: bool
    data: OutputT | None
    warnings: list[str]
    errors: list[str]
    metadata: SkillMetadata


class Skill(ABC, Generic[InputT, OutputT]):
    """Base typed contract every skill must implement."""

    name: str
    version: str
    description: str
    input_schema: str
    output_schema: str

    @abstractmethod
    def execute(self, payload: InputT) -> SkillResult[OutputT]:
        """Execute the skill and return a standard envelope."""


def new_run_id() -> str:
    """Generate a deterministic-format run identifier."""

    return str(uuid.uuid4())


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""

    return datetime.now(UTC).isoformat()
