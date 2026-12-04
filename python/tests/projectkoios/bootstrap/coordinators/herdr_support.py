from __future__ import annotations

import subprocess
from collections.abc import Mapping
from pathlib import Path


def coordinator_repository_root(tmp_path: Path) -> Path:
    """Create the repository markers required by coordinator tests."""
    (tmp_path / "maps").mkdir(parents=True)
    (tmp_path / "AGENTS.md").write_text(
        "# Test instructions\n",
        encoding="utf-8",
    )
    (tmp_path / "maps/repositories.md").write_text(
        "# Test repository map\n",
        encoding="utf-8",
    )
    return tmp_path


def herdr_environment(**overrides: str) -> dict[str, str]:
    """Return complete synthetic Herdr environment evidence."""
    environment = {
        "HERDR_ENV": "1",
        "HERDR_BIN_PATH": "/test/bin/herdr",
        "HERDR_PANE_ID": "workspace:pane",
        "HERDR_SOCKET_PATH": "/test/herdr.sock",
        "HERDR_TAB_ID": "workspace:tab",
        "HERDR_WORKSPACE_ID": "workspace",
    }
    environment.update(overrides)
    return environment


class HerdrVersionRunner:
    """Record Herdr calls and return one configured version result."""

    def __init__(self, version: str = "0.9.5") -> None:
        self.version = version
        self.calls: list[tuple[str, ...]] = []

    def __call__(
        self,
        command: tuple[str, ...],
        _environment: Mapping[str, str],
        _timeout_seconds: float,
    ) -> subprocess.CompletedProcess[str]:
        self.calls.append(command)
        return subprocess.CompletedProcess(
            command,
            0,
            f"herdr {self.version}\n",
            "",
        )
