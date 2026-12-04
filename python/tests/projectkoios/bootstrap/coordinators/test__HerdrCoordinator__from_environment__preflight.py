from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.coordinators.herdr import (
    HerdrCoordinator,
    HerdrCoordinatorError,
)
from projectkoios.bootstrap.integrations.herdr.session.continuity import (
    HerdrIntegrationError,
)

from .herdr_support import coordinator_repository_root, herdr_environment


def test__unmanaged_environment__rejects(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)

    with pytest.raises(HerdrIntegrationError, match="HERDR_ENV=1"):
        HerdrCoordinator.from_environment(root, environ={})


def test__missing_repository_markers__rejects(tmp_path: Path) -> None:
    with pytest.raises(
        HerdrCoordinatorError,
        match=r"missing: AGENTS\.md, maps/repositories\.md",
    ):
        HerdrCoordinator.from_environment(
            tmp_path,
            environ=herdr_environment(),
            find_executable=lambda _command: "/test/bin/pi",
        )


def test__missing_pi__reports_command_not_found_status(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)

    with pytest.raises(
        HerdrCoordinatorError,
        match="not available on PATH",
    ) as raised:
        HerdrCoordinator.from_environment(
            root,
            environ=herdr_environment(),
            find_executable=lambda _command: None,
        )

    assert raised.value.exit_code == 127


def test__foreign_repository_name__rejects(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)

    with pytest.raises(
        HerdrCoordinatorError,
        match="identify the bootstrap root",
    ):
        HerdrCoordinator.from_environment(
            root,
            environ=herdr_environment(
                PROJECTKOIOS_COORDINATOR_NAME="other-repository:task"
            ),
            find_executable=lambda _command: "/test/bin/pi",
        )


def test__valid_evidence__builds_canonical_coordinator(tmp_path: Path) -> None:
    root = coordinator_repository_root(tmp_path)

    coordinator = HerdrCoordinator.from_environment(
        root,
        environ=herdr_environment(),
        find_executable=lambda _command: "/test/bin/pi",
    )

    assert coordinator.repository_root == root.resolve()
    assert coordinator.pi_executable == Path("/test/bin/pi")
    assert coordinator.session_name == "projectkoios-bootstrap:coordination"
    assert coordinator.herdr.environment["HERDR_WORKSPACE_ID"] == "workspace"
