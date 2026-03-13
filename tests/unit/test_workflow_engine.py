from lacroisette.workflows.engine import WorkflowStep, run_workflow


def test_run_workflow_success_with_checkpoints() -> None:
    steps = [
        WorkflowStep(name="step_one", executor=lambda state: {"value": 2}, checkpoint=True),
        WorkflowStep(
            name="step_two",
            executor=lambda state: state["step_one"]["value"] * 3,
            checkpoint=True,
        ),
    ]

    result = run_workflow(workflow_name="demo", steps=steps, workflow_input={"seed": 1})

    assert result.status == "success"
    assert result.outputs["step_two"] == 6
    assert "step_one" in result.checkpoints
    assert len(result.step_records) == 2


def test_run_workflow_retries_then_succeeds() -> None:
    attempts = {"count": 0}

    def flaky_step(_: dict[str, object]) -> str:
        attempts["count"] += 1
        if attempts["count"] < 2:
            raise ValueError("temporary")
        return "ok"

    result = run_workflow(
        workflow_name="retry-demo",
        steps=[WorkflowStep(name="flaky", executor=flaky_step, retries=1)],
        workflow_input={},
    )

    assert result.status == "success"
    assert result.outputs["flaky"] == "ok"
    assert result.step_records[0].attempt_count == 2


def test_run_workflow_fails_after_retry_budget() -> None:
    def always_fail(_: dict[str, object]) -> str:
        raise ValueError("boom")

    result = run_workflow(
        workflow_name="fail-demo",
        steps=[WorkflowStep(name="bad", executor=always_fail, retries=1)],
        workflow_input={},
    )

    assert result.status == "failed"
    assert result.errors
    assert result.step_records[0].status == "failed"
