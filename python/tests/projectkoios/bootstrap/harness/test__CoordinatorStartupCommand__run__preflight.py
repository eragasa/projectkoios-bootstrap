from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from projectkoios.bootstrap.harness.coordinator_startup import (
    CoordinatorLaunch,
    CoordinatorStartupCommand,
)

from .coordinator_startup_support import coordinator_repository_root


def test__unmanaged_environment__renders_bounded_error(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    command = CoordinatorStartupCommand(tmp_path, environ={})

    status = command.run(())

    captured = capsys.readouterr()
    assert status == 2
    assert captured.out == ""
    assert captured.err.startswith("error: ")
    assert "must run in a Herdr-managed pane" in captured.err


def test__mismatched_herdr__stops_before_pi_execution(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = coordinator_repository_root(tmp_path)
    executions: list[CoordinatorLaunch] = []

    def run_version(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            command,
            0,
            "herdr 0.9.4\n",
            "",
        )

    monkeypatch.setattr(
        CoordinatorLaunch,
        "execute",
        lambda self: executions.append(self),
    )
    command = CoordinatorStartupCommand(
        root,
        environ={
            "HERDR_ENV": "1",
            "HERDR_BIN_PATH": "/test/bin/herdr",
        },
        find_executable=lambda _command: "/test/bin/pi",
        version_runner=run_version,
    )

    status = command.run(())

    captured = capsys.readouterr()
    assert status == 2
    assert captured.out == ""
    assert "expected 0.9.5, observed 0.9.4" in captured.err
    assert executions == []
