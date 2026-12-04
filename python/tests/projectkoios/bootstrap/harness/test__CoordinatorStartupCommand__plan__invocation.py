from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.harness.coordinator_startup import (
    COORDINATOR_REPOSITORY_NAME,
    DEFAULT_SESSION_TASK,
    CoordinatorStartupCommand,
    CoordinatorStartupPrompt,
)

from .coordinator_startup_support import coordinator_repository_root


def test__customized_arguments__preserve_fixed_order(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)
    session_name = "projectkoios-bootstrap:test-coordinator"
    prompt = CoordinatorStartupPrompt("test-herdr")
    command = CoordinatorStartupCommand(
        root,
        environ={
            "HERDR_ENV": "1",
            "PROJECTKOIOS_COORDINATOR_NAME": session_name,
        },
        find_executable=lambda _command: "/test/bin/pi",
        prompt=prompt,
    )

    launch = command.plan(("--model", "test-model"))

    assert launch.repository_root == root.resolve()
    assert launch.executable == "/test/bin/pi"
    assert launch.argv == (
        "/test/bin/pi",
        "--model",
        "test-model",
        "--name",
        session_name,
        "--",
        prompt.render(),
    )


def test__relative_executable__becomes_absolute_before_chdir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    launch_directory = tmp_path / "launch"
    launch_directory.mkdir()
    root = coordinator_repository_root(tmp_path / "repository")
    monkeypatch.chdir(launch_directory)
    command = CoordinatorStartupCommand(
        root,
        environ={"HERDR_ENV": "1"},
        find_executable=lambda _command: "relative-bin/pi",
    )

    launch = command.plan()

    assert launch.executable == str(
        (launch_directory / "relative-bin/pi").resolve()
    )
    assert launch.argv[0] == launch.executable


def test__empty_name_override__uses_default_identity(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)
    command = CoordinatorStartupCommand(
        root,
        environ={
            "HERDR_ENV": "1",
            "PROJECTKOIOS_COORDINATOR_NAME": "",
        },
        find_executable=lambda _command: "/test/bin/pi",
    )

    launch = command.plan()

    assert launch.argv[1:3] == (
        "--name",
        f"{COORDINATOR_REPOSITORY_NAME}:{DEFAULT_SESSION_TASK}",
    )
