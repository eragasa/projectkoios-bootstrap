from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from projectkoios.bootstrap.integrations.herdr.version import (
    HerdrVersionError,
    require_reviewed_herdr_version,
)

_EXECUTABLE = Path("/test/bin/herdr")
_ENVIRONMENT = {"HERDR_BIN_PATH": str(_EXECUTABLE)}


def _completed(
    command: tuple[str, ...],
    *,
    returncode: int = 0,
    stdout: str = "",
    stderr: str = "",
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(command, returncode, stdout, stderr)


def test_exact_reviewed_version_is_returned() -> None:
    calls: list[tuple[tuple[str, ...], float]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append((command, timeout))
        return _completed(command, stdout="herdr 0.9.5\n")

    observed = require_reviewed_herdr_version(
        _ENVIRONMENT,
        runner=run,
        timeout_seconds=3.0,
    )

    assert observed == "0.9.5"
    assert calls == [((str(_EXECUTABLE), "--version"), 3.0)]


def test_mismatched_version_reports_expected_and_observed() -> None:
    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        return _completed(command, stdout="herdr 0.9.4\n")

    with pytest.raises(
        HerdrVersionError,
        match=r"expected 0\.9\.5, observed 0\.9\.4",
    ):
        require_reviewed_herdr_version(_ENVIRONMENT, runner=run)


@pytest.mark.parametrize("output", ["", "0.9.5", "herdr v0.9.5", "noise"])
def test_malformed_version_output_fails_closed(output: str) -> None:
    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        return _completed(command, stdout=output)

    with pytest.raises(HerdrVersionError, match="output is malformed"):
        require_reviewed_herdr_version(_ENVIRONMENT, runner=run)


def test_version_timeout_fails_closed() -> None:
    def run(
        command: tuple[str, ...],
        _environment: object,
        timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        raise subprocess.TimeoutExpired(command, timeout)

    with pytest.raises(HerdrVersionError, match="timed out"):
        require_reviewed_herdr_version(_ENVIRONMENT, runner=run)


def test_version_command_failure_is_bounded() -> None:
    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        return _completed(command, returncode=9, stderr="x" * 1000)

    with pytest.raises(
        HerdrVersionError, match="version check failed"
    ) as raised:
        require_reviewed_herdr_version(_ENVIRONMENT, runner=run)

    assert len(str(raised.value)) < 550


def test_missing_or_relative_executable_fails_before_command() -> None:
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return _completed(command)

    with pytest.raises(HerdrVersionError, match="missing HERDR_BIN_PATH"):
        require_reviewed_herdr_version({}, runner=run)
    with pytest.raises(HerdrVersionError, match="must be absolute"):
        require_reviewed_herdr_version(
            {"HERDR_BIN_PATH": "herdr"}, runner=run
        )

    assert calls == []
