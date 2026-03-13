from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys


def test_main_entrypoint_outputs_healthcheck() -> None:
    src_path = str(Path(__file__).resolve().parents[2] / "src")
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{src_path}{os.pathsep}{env.get('PYTHONPATH', '')}".rstrip(os.pathsep)

    completed = subprocess.run(
        [sys.executable, "-m", "lacroisette.main"],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )

    lines = [line for line in completed.stdout.splitlines() if line.strip()]
    assert lines, "Expected healthcheck output"
    payload = json.loads(lines[-1])

    assert payload["success"] is True
    assert payload["service"] == "lacroisette"
