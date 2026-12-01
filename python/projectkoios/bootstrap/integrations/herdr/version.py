"""Bounded observation of the inherited Herdr executable version."""

from __future__ import annotations

import re
import subprocess
from collections.abc import Callable, Mapping
from pathlib import Path

from projectkoios.bootstrap.integrations.herdr.references import (
    HERDR_DOCUMENTATION_BASELINE,
)

_ERROR_LIMIT = 500
_VERSION_PATTERN = re.compile(r"^herdr (?P<version>[0-9]+\.[0-9]+\.[0-9]+)$")

VersionCommandRunner = Callable[
    [tuple[str, ...], Mapping[str, str], float],
    subprocess.CompletedProcess[str],
]


class HerdrVersionError(RuntimeError):
    """A fail-closed Herdr version-observation error."""

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


def require_reviewed_herdr_version(
    environment: Mapping[str, str],
    *,
    runner: VersionCommandRunner | None = None,
    timeout_seconds: float = 5.0,
) -> str:
    """Return the exact reviewed version or fail before dependent mutation."""
    raw_executable = environment.get("HERDR_BIN_PATH")
    if not raw_executable:
        raise HerdrVersionError(
            "Herdr-managed environment is missing HERDR_BIN_PATH"
        )
    executable = Path(raw_executable)
    if not executable.is_absolute():
        raise HerdrVersionError("HERDR_BIN_PATH must be absolute")

    command = (str(executable.resolve()), "--version")
    command_runner = _run_command if runner is None else runner
    try:
        result = command_runner(command, environment, timeout_seconds)
    except subprocess.TimeoutExpired as error:
        raise HerdrVersionError("Herdr version check timed out") from error
    except OSError as error:
        raise HerdrVersionError(
            f"could not execute Herdr version check: {_bounded(str(error))}",
            exit_code=127,
        ) from error

    if result.returncode != 0:
        detail = _bounded(result.stderr.strip())
        suffix = f": {detail}" if detail else ""
        raise HerdrVersionError(f"Herdr version check failed{suffix}")

    output = result.stdout.strip()
    match = _VERSION_PATTERN.fullmatch(output)
    if match is None:
        raise HerdrVersionError(
            f"Herdr version output is malformed: {_bounded(output)!r}"
        )
    observed = match.group("version")
    if observed != HERDR_DOCUMENTATION_BASELINE:
        raise HerdrVersionError(
            "unsupported Herdr version: expected "
            f"{HERDR_DOCUMENTATION_BASELINE}, observed {observed}"
        )
    return observed


def _run_command(
    command: tuple[str, ...],
    environment: Mapping[str, str],
    timeout_seconds: float,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        check=False,
        capture_output=True,
        env=dict(environment),
        text=True,
        timeout=timeout_seconds,
    )


def _bounded(value: str) -> str:
    return value[:_ERROR_LIMIT]


__all__ = [
    "HerdrVersionError",
    "VersionCommandRunner",
    "require_reviewed_herdr_version",
]
