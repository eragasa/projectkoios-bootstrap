from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.repository.git.staged_snapshot import (
    ShellSyntaxVerification,
    StagedSnapshotVerificationError,
)


def _launcher(path: Path, source: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/bin/sh\n{source}", encoding="utf-8")


def test__verify__valid_recursive_launchers__passes(tmp_path: Path) -> None:
    _launcher(tmp_path / "scripts" / "command", "printf 'ok\\n'\n")
    _launcher(tmp_path / "scripts" / "lib" / "helper", "exit 0\n")
    (tmp_path / "scripts" / "python-command").write_text(
        "#!/usr/bin/env python3.14\n",
        encoding="utf-8",
    )

    ShellSyntaxVerification().verify(tmp_path)


def test__verify__invalid_launcher__fails_with_relative_path(
    tmp_path: Path,
) -> None:
    _launcher(tmp_path / "scripts" / "broken", "if true; then\n")

    with pytest.raises(
        StagedSnapshotVerificationError,
        match=r"invalid shell syntax: scripts/broken",
    ):
        ShellSyntaxVerification().verify(tmp_path)


def test__verify__no_shell_launchers__fails(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()

    with pytest.raises(
        StagedSnapshotVerificationError,
        match="no #!/bin/sh launchers found",
    ):
        ShellSyntaxVerification().verify(tmp_path)
