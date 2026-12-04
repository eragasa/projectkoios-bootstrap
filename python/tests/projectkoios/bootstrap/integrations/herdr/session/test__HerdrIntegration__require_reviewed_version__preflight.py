from __future__ import annotations

import subprocess
from collections.abc import Mapping

import pytest
from projectkoios.bootstrap.integrations.herdr.session.continuity import (
    CommandRunner,
    HerdrIntegration,
    HerdrIntegrationError,
)

_ENVIRONMENT = {
    "HERDR_ENV": "1",
    "HERDR_BIN_PATH": "/test/bin/herdr",
    "HERDR_PANE_ID": "workspace:pane",
    "HERDR_SOCKET_PATH": "/test/herdr.sock",
    "HERDR_TAB_ID": "workspace:tab",
    "HERDR_WORKSPACE_ID": "workspace",
}


def _runner(
    version: str,
    calls: list[tuple[str, ...]],
) -> CommandRunner:
    def run(
        command: tuple[str, ...],
        _environment: Mapping[str, str],
        _timeout_seconds: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return subprocess.CompletedProcess(
            command,
            0,
            f"herdr {version}\n",
            "",
        )

    return run


def test__reviewed_version__returns_exact_value() -> None:
    calls: list[tuple[str, ...]] = []
    integration = HerdrIntegration.from_environment(
        environ=_ENVIRONMENT,
        runner=_runner("0.9.5", calls),
    )

    version = integration.require_reviewed_version()

    assert version == "0.9.5"
    assert calls == [("/test/bin/herdr", "--version")]


def test__mismatched_version__fails_closed() -> None:
    integration = HerdrIntegration.from_environment(
        environ=_ENVIRONMENT,
        runner=_runner("0.9.4", []),
    )

    with pytest.raises(
        HerdrIntegrationError,
        match=r"expected 0\.9\.5, observed 0\.9\.4",
    ):
        integration.require_reviewed_version()
