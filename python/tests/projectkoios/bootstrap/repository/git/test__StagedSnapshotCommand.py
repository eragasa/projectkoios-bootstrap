from __future__ import annotations

import sys
from pathlib import Path

from projectkoios.bootstrap.repository.git.staged_snapshot import (
    ShellSyntaxVerification,
    VerificationCommand,
)
from projectkoios.bootstrap.repository.git.staged_snapshot_command import (
    StagedSnapshotCommand,
)


def test__verification__reviewed_checks__are_complete_and_ordered() -> None:
    command = StagedSnapshotCommand(default_python=Path(sys.executable))

    verification = command.verification(repository_root=Path("/repository"))

    assert tuple(check.label for check in verification.checks) == (
        "shell-syntax",
        "tests",
        "lint",
        "format",
        "types",
    )
    assert isinstance(verification.checks[0], ShellSyntaxVerification)
    for check in verification.checks[1:]:
        assert isinstance(check, VerificationCommand)
        assert check.arguments[0] == str(Path(sys.executable).absolute())
