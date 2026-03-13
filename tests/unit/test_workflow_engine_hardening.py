from lacroisette.workflows.engine import WorkflowStep, run_workflow


def test_workflow_engine_idempotency_returns_cached_result() -> None:
    counter = {"n": 0}

    def step(_: dict[str, object]) -> int:
        counter["n"] += 1
        return counter["n"]

    first = run_workflow(
        workflow_name="idem",
        steps=[WorkflowStep(name="s1", executor=step)],
        workflow_input={},
        idempotency_key="idem-1",
    )
    second = run_workflow(
        workflow_name="idem",
        steps=[WorkflowStep(name="s1", executor=step)],
        workflow_input={},
        idempotency_key="idem-1",
    )

    assert first.outputs["s1"] == 1
    assert second.outputs["s1"] == 1
    assert counter["n"] == 1


def test_workflow_engine_timeout_creates_dead_letter() -> None:
    def slow(_: dict[str, object]) -> str:
        import time

        time.sleep(0.05)
        return "ok"

    result = run_workflow(
        workflow_name="timeout",
        steps=[WorkflowStep(name="slow", executor=slow, timeout_seconds=0.001, retries=0)],
        workflow_input={},
    )

    assert result.status == "failed"
    assert result.dead_letters
