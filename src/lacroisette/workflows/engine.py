"""Deterministic workflow engine primitives."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from dataclasses import dataclass
from datetime import UTC, datetime
import time
import uuid

from lacroisette.core.hardening import DeadLetterRecord, IdempotencyStore
from lacroisette.core.logger import get_logger

DEFAULT_IDEMPOTENCY_STORE = IdempotencyStore()


@dataclass(frozen=True)
class WorkflowStep:
    """Single workflow step configuration."""

    name: str
    executor: object
    retries: int = 0
    checkpoint: bool = False
    timeout_seconds: float | None = None
    dead_letter_on_failure: bool = True


@dataclass(frozen=True)
class StepRunRecord:
    """Auditable step execution record."""

    step_name: str
    status: str
    attempt_count: int
    started_at: str
    ended_at: str
    duration_ms: float
    error: str | None


@dataclass(frozen=True)
class WorkflowRunResult:
    """Workflow run output with auditable records and artifacts."""

    workflow_name: str
    run_id: str
    status: str
    started_at: str
    ended_at: str
    duration_ms: float
    step_records: list[StepRunRecord]
    outputs: dict[str, object]
    checkpoints: dict[str, object]
    errors: list[str]
    dead_letters: list[DeadLetterRecord]
    idempotency_key: str | None


def run_workflow(
    *,
    workflow_name: str,
    steps: list[WorkflowStep],
    workflow_input: dict[str, object] | None = None,
    idempotency_key: str | None = None,
    idempotency_store: IdempotencyStore | None = None,
) -> WorkflowRunResult:
    """Run deterministic workflow steps with retries/checkpoints/failure handling."""

    if not workflow_name.strip():
        raise ValueError("workflow_name must not be empty")
    if not steps:
        raise ValueError("steps must not be empty")

    store = idempotency_store or DEFAULT_IDEMPOTENCY_STORE
    if idempotency_key:
        existing = store.get(idempotency_key)
        if isinstance(existing, WorkflowRunResult):
            return existing

    logger = get_logger("lacroisette.workflows.engine")
    run_id = uuid.uuid4().hex
    started = datetime.now(UTC)
    started_ns = time.perf_counter_ns()

    logger.info(f"workflow_started name={workflow_name} run_id={run_id} step_count={len(steps)}")

    state: dict[str, object] = {"input": workflow_input or {}}
    outputs: dict[str, object] = {}
    checkpoints: dict[str, object] = {}
    records: list[StepRunRecord] = []
    errors: list[str] = []
    dead_letters: list[DeadLetterRecord] = []

    for step in steps:
        if not step.name.strip():
            raise ValueError("step name must not be empty")
        if not callable(step.executor):
            raise ValueError(f"step executor must be callable: {step.name}")
        if step.retries < 0:
            raise ValueError(f"step retries must be >= 0: {step.name}")
        if step.timeout_seconds is not None and step.timeout_seconds <= 0:
            raise ValueError(f"step timeout_seconds must be > 0: {step.name}")

        attempt = 0
        step_start = datetime.now(UTC)
        step_start_ns = time.perf_counter_ns()

        while attempt <= step.retries:
            attempt += 1
            try:
                logger.info(
                    f"workflow_step_started run_id={run_id} step={step.name} attempt={attempt}/{step.retries + 1}"
                )

                if step.timeout_seconds is None:
                    output = step.executor(state)
                else:
                    with ThreadPoolExecutor(max_workers=1) as executor:
                        future = executor.submit(step.executor, state)
                        output = future.result(timeout=step.timeout_seconds)

                state[step.name] = output
                outputs[step.name] = output

                if step.checkpoint:
                    checkpoints[step.name] = output

                step_end = datetime.now(UTC)
                duration_ms = (time.perf_counter_ns() - step_start_ns) / 1_000_000
                records.append(
                    StepRunRecord(
                        step_name=step.name,
                        status="success",
                        attempt_count=attempt,
                        started_at=step_start.isoformat(),
                        ended_at=step_end.isoformat(),
                        duration_ms=round(duration_ms, 3),
                        error=None,
                    )
                )
                logger.info(f"workflow_step_finished run_id={run_id} step={step.name} status=success")
                break
            except FutureTimeoutError:
                exc = TimeoutError(f"step '{step.name}' timed out")
                if attempt > step.retries:
                    result = _build_failure_result(
                        workflow_name=workflow_name,
                        run_id=run_id,
                        started=started,
                        started_ns=started_ns,
                        step=step,
                        attempt=attempt,
                        step_start=step_start,
                        step_start_ns=step_start_ns,
                        error=exc,
                        records=records,
                        outputs=outputs,
                        checkpoints=checkpoints,
                        errors=errors,
                        dead_letters=dead_letters,
                        idempotency_key=idempotency_key,
                    )
                    if idempotency_key:
                        store.set(idempotency_key, result)
                    return result
            except Exception as exc:  # noqa: BLE001
                if attempt > step.retries:
                    result = _build_failure_result(
                        workflow_name=workflow_name,
                        run_id=run_id,
                        started=started,
                        started_ns=started_ns,
                        step=step,
                        attempt=attempt,
                        step_start=step_start,
                        step_start_ns=step_start_ns,
                        error=exc,
                        records=records,
                        outputs=outputs,
                        checkpoints=checkpoints,
                        errors=errors,
                        dead_letters=dead_letters,
                        idempotency_key=idempotency_key,
                    )
                    if idempotency_key:
                        store.set(idempotency_key, result)
                    return result

    ended = datetime.now(UTC)
    total_ms = (time.perf_counter_ns() - started_ns) / 1_000_000
    logger.info(f"workflow_finished name={workflow_name} run_id={run_id} status=success")
    result = WorkflowRunResult(
        workflow_name=workflow_name,
        run_id=run_id,
        status="success",
        started_at=started.isoformat(),
        ended_at=ended.isoformat(),
        duration_ms=round(total_ms, 3),
        step_records=records,
        outputs=outputs,
        checkpoints=checkpoints,
        errors=errors,
        dead_letters=dead_letters,
        idempotency_key=idempotency_key,
    )
    if idempotency_key:
        store.set(idempotency_key, result)
    return result


def _build_failure_result(
    *,
    workflow_name: str,
    run_id: str,
    started: datetime,
    started_ns: int,
    step: WorkflowStep,
    attempt: int,
    step_start: datetime,
    step_start_ns: int,
    error: Exception,
    records: list[StepRunRecord],
    outputs: dict[str, object],
    checkpoints: dict[str, object],
    errors: list[str],
    dead_letters: list[DeadLetterRecord],
    idempotency_key: str | None,
) -> WorkflowRunResult:
    step_end = datetime.now(UTC)
    duration_ms = (time.perf_counter_ns() - step_start_ns) / 1_000_000
    error_text = f"step '{step.name}' failed after {attempt} attempts: {error}"
    errors.append(error_text)
    records.append(
        StepRunRecord(
            step_name=step.name,
            status="failed",
            attempt_count=attempt,
            started_at=step_start.isoformat(),
            ended_at=step_end.isoformat(),
            duration_ms=round(duration_ms, 3),
            error=str(error),
        )
    )

    if step.dead_letter_on_failure:
        dead_letters.append(
            DeadLetterRecord(
                scope="workflow_step",
                reference_id=f"{workflow_name}:{step.name}:{run_id}",
                reason=str(error),
                created_at_unix=time.time(),
            )
        )

    ended = datetime.now(UTC)
    total_ms = (time.perf_counter_ns() - started_ns) / 1_000_000
    get_logger("lacroisette.workflows.engine").info(
        f"workflow_finished name={workflow_name} run_id={run_id} status=failed"
    )
    return WorkflowRunResult(
        workflow_name=workflow_name,
        run_id=run_id,
        status="failed",
        started_at=started.isoformat(),
        ended_at=ended.isoformat(),
        duration_ms=round(total_ms, 3),
        step_records=records,
        outputs=outputs,
        checkpoints=checkpoints,
        errors=errors,
        dead_letters=dead_letters,
        idempotency_key=idempotency_key,
    )
