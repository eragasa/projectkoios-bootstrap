from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.coordinators.herdr import (
    HerdrCoordinator,
    HerdrCoordinatorError,
)

from .herdr_support import coordinator_repository_root, herdr_environment


def _coordinator(tmp_path: Path) -> HerdrCoordinator:
    root = coordinator_repository_root(tmp_path)
    return HerdrCoordinator.from_environment(
        root,
        environ=herdr_environment(),
        find_executable=lambda _command: "/test/bin/pi",
    )


def test__caller_option_terminator__rejects(tmp_path: Path) -> None:
    coordinator = _coordinator(tmp_path)

    with pytest.raises(
        HerdrCoordinatorError,
        match="launcher supplies it after its fixed options",
    ):
        coordinator.plan(("--model", "test", "--"))
