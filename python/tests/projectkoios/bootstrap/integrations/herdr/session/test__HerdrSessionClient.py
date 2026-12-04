from __future__ import annotations

import subprocess
from pathlib import Path

from projectkoios.bootstrap.integrations.herdr.session.launch import (
    HerdrSessionClient,
)


def test_plan_tab_returns_exact_arguments_without_invocation() -> None:
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    client = HerdrSessionClient(
        executable=Path("/test/bin/herdr"),
        workspace_id="w1",
        environment={"HERDR_WORKSPACE_ID": "w1"},
        runner=run,
    )

    plan = client.plan_tab(
        cwd=Path("/test/repository"),
        label="projectkoios-example:task",
        focus=False,
    )

    assert plan.arguments == (
        "/test/bin/herdr",
        "tab",
        "create",
        "--workspace",
        "w1",
        "--cwd",
        "/test/repository",
        "--label",
        "projectkoios-example:task",
        "--no-focus",
    )
    assert calls == []
