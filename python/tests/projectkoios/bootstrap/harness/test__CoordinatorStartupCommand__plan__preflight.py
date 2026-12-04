from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.harness.coordinator_startup import (
    CoordinatorStartupCommand,
    CoordinatorStartupError,
)

from .coordinator_startup_support import coordinator_repository_root


def test__outside_herdr__rejects(tmp_path: Path) -> None:
    command = CoordinatorStartupCommand(tmp_path, environ={})

    with pytest.raises(
        CoordinatorStartupError,
        match="must run in a Herdr-managed pane",
    ) as raised:
        command.plan()

    assert raised.value.exit_code == 2


def test__caller_option_terminator__rejects(tmp_path: Path) -> None:
    command = CoordinatorStartupCommand(
        tmp_path,
        environ={"HERDR_ENV": "1"},
    )

    with pytest.raises(
        CoordinatorStartupError,
        match="launcher supplies it after its fixed options",
    ):
        command.plan(("--model", "test", "--"))


def test__missing_repository_markers__rejects(tmp_path: Path) -> None:
    command = CoordinatorStartupCommand(
        tmp_path,
        environ={"HERDR_ENV": "1"},
        find_executable=lambda _command: "/test/bin/pi",
    )

    with pytest.raises(
        CoordinatorStartupError,
        match=r"missing: AGENTS\.md, maps/repositories\.md",
    ):
        command.plan()


def test__missing_pi__reports_command_not_found_status(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)
    command = CoordinatorStartupCommand(
        root,
        environ={"HERDR_ENV": "1"},
        find_executable=lambda _command: None,
    )

    with pytest.raises(
        CoordinatorStartupError,
        match="not available on PATH",
    ) as raised:
        command.plan()

    assert raised.value.exit_code == 127


def test__foreign_repository_name__rejects(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)
    command = CoordinatorStartupCommand(
        root,
        environ={
            "HERDR_ENV": "1",
            "PROJECTKOIOS_COORDINATOR_NAME": "other-repository:task",
        },
        find_executable=lambda _command: "/test/bin/pi",
    )

    with pytest.raises(
        CoordinatorStartupError,
        match="identify the bootstrap root",
    ):
        command.plan()
