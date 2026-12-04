from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.coordinators import herdr as herdr_coordinator
from projectkoios.bootstrap.coordinators.herdr import HerdrCoordinator
from projectkoios.bootstrap.integrations.herdr.session.continuity import (
    HerdrIntegrationError,
)

from .herdr_support import (
    HerdrVersionRunner,
    coordinator_repository_root,
    herdr_environment,
)


def _coordinator(
    tmp_path: Path,
    runner: HerdrVersionRunner,
) -> HerdrCoordinator:
    root = coordinator_repository_root(tmp_path)
    return HerdrCoordinator.from_environment(
        root,
        environ=herdr_environment(),
        find_executable=lambda _command: "/test/bin/pi",
        herdr_runner=runner,
    )


def test__reviewed_herdr__changes_directory_then_executes_pi(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runner = HerdrVersionRunner()
    coordinator = _coordinator(tmp_path, runner)
    calls: list[tuple[object, ...]] = []
    monkeypatch.setattr(
        herdr_coordinator.os,
        "chdir",
        lambda path: calls.append(("chdir", path)),
    )
    monkeypatch.setattr(
        herdr_coordinator.os,
        "execv",
        lambda executable, argv: calls.append(
            ("execv", executable, tuple(argv))
        ),
    )

    coordinator.start(("--model", "test-model"))

    assert runner.calls == [("/test/bin/herdr", "--version")]
    assert calls == [
        ("chdir", coordinator.repository_root),
        (
            "execv",
            "/test/bin/pi",
            (
                "/test/bin/pi",
                "--model",
                "test-model",
                "--name",
                "projectkoios-bootstrap:coordination",
                "--",
                coordinator.startup_prompt(),
            ),
        ),
    ]


def test__mismatched_herdr__stops_before_process_replacement(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runner = HerdrVersionRunner("0.9.4")
    coordinator = _coordinator(tmp_path, runner)
    calls: list[str] = []
    monkeypatch.setattr(
        herdr_coordinator.os,
        "chdir",
        lambda _path: calls.append("chdir"),
    )
    monkeypatch.setattr(
        herdr_coordinator.os,
        "execv",
        lambda _executable, _argv: calls.append("execv"),
    )

    with pytest.raises(
        HerdrIntegrationError,
        match=r"expected 0\.9\.5, observed 0\.9\.4",
    ):
        coordinator.start()

    assert calls == []
