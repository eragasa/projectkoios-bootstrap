from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.coordinators.herdr import (
    COORDINATOR_REPOSITORY_NAME,
    DEFAULT_SESSION_TASK,
    HerdrCoordinator,
)

from .herdr_support import coordinator_repository_root, herdr_environment


def test__customized_arguments__preserve_fixed_order(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)
    session_name = "projectkoios-bootstrap:test-coordinator"
    coordinator = HerdrCoordinator.from_environment(
        root,
        environ=herdr_environment(PROJECTKOIOS_COORDINATOR_NAME=session_name),
        find_executable=lambda _command: "/test/bin/pi",
    )

    plan = coordinator.plan(("--model", "test-model"))

    assert plan.repository_root == root.resolve()
    assert plan.pi_executable == Path("/test/bin/pi")
    assert plan.argv == (
        "/test/bin/pi",
        "--model",
        "test-model",
        "--name",
        session_name,
        "--",
        coordinator.startup_prompt(),
    )


def test__relative_executable__becomes_absolute_before_start(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    launch_directory = tmp_path / "launch"
    launch_directory.mkdir()
    root = coordinator_repository_root(tmp_path / "repository")
    monkeypatch.chdir(launch_directory)
    coordinator = HerdrCoordinator.from_environment(
        root,
        environ=herdr_environment(),
        find_executable=lambda _command: "relative-bin/pi",
    )

    plan = coordinator.plan()

    assert (
        plan.pi_executable == (launch_directory / "relative-bin/pi").resolve()
    )
    assert plan.argv[0] == str(plan.pi_executable)


def test__empty_name_override__uses_default_identity(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)
    coordinator = HerdrCoordinator.from_environment(
        root,
        environ=herdr_environment(PROJECTKOIOS_COORDINATOR_NAME=""),
        find_executable=lambda _command: "/test/bin/pi",
    )

    plan = coordinator.plan()

    assert plan.argv[1:3] == (
        "--name",
        f"{COORDINATOR_REPOSITORY_NAME}:{DEFAULT_SESSION_TASK}",
    )
