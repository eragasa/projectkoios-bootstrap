"""Command composition for exact staged-snapshot verification."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from projectkoios.bootstrap.repository.git.staged_snapshot import (
    ShellSyntaxVerification,
    StagedSnapshotVerification,
    StagedSnapshotVerificationError,
    StagedSnapshotVerifier,
    VerificationCommand,
)


@dataclass(frozen=True)
class StagedSnapshotCommand:
    """Build and execute Bootstrap's reviewed staged verification plan.

    Parameters
    ----------
    verifier
        Object that materializes and verifies the exact Git index.
    default_python
        Configured Python executable used by the validation commands.
    """

    verifier: StagedSnapshotVerifier = field(
        default_factory=StagedSnapshotVerifier
    )
    default_python: Path = field(default_factory=lambda: Path(sys.executable))

    def verification(
        self,
        *,
        repository_root: Path,
        python: Path | None = None,
    ) -> StagedSnapshotVerification:
        """Create the ordered Bootstrap verification contract.

        Parameters
        ----------
        repository_root
            Absolute canonical Git worktree root whose index is verified.
        python
            Optional configured development interpreter. ``None`` uses the
            command's default interpreter.

        Returns
        -------
        StagedSnapshotVerification
            Shell syntax, test, lint, formatting, and type checks in order.
        """
        executable = str(
            (self.default_python if python is None else python).absolute()
        )
        return StagedSnapshotVerification(
            repository_root=repository_root,
            checks=(
                ShellSyntaxVerification(),
                VerificationCommand(
                    label="tests",
                    arguments=(
                        executable,
                        "-m",
                        "pytest",
                        "-q",
                        "-c",
                        "python/pyproject.toml",
                        "python/tests",
                    ),
                ),
                VerificationCommand(
                    label="lint",
                    arguments=(
                        executable,
                        "-m",
                        "ruff",
                        "check",
                        "--config",
                        "python/pyproject.toml",
                        "python/src",
                        "python/tests",
                    ),
                ),
                VerificationCommand(
                    label="format",
                    arguments=(
                        executable,
                        "-m",
                        "ruff",
                        "format",
                        "--check",
                        "--config",
                        "python/pyproject.toml",
                        "python/src",
                        "python/tests",
                    ),
                ),
                VerificationCommand(
                    label="types",
                    arguments=(
                        executable,
                        "-m",
                        "mypy",
                        "--config-file",
                        "python/pyproject.toml",
                        "python/src",
                        "python/tests",
                    ),
                ),
            ),
        )

    def run(self, argv: Sequence[str] | None = None) -> int:
        """Parse command arguments and verify the exact staged snapshot.

        Parameters
        ----------
        argv
            Command arguments excluding the executable name. ``None`` uses the
            current process arguments.

        Returns
        -------
        int
            Zero on successful verification and one on a bounded failure.
        """
        parser = argparse.ArgumentParser(
            prog="verify-staged-snapshot",
            description="Verify the exact staged bootstrap snapshot",
        )
        parser.add_argument(
            "--repository",
            type=Path,
            default=Path.cwd(),
            help="absolute canonical Git worktree root",
        )
        parser.add_argument(
            "--python",
            type=Path,
            default=self.default_python,
            help="Python executable containing the development dependencies",
        )
        options = parser.parse_args(argv)
        try:
            result = self.verifier.verify(
                self.verification(
                    repository_root=options.repository,
                    python=options.python,
                )
            )
        except StagedSnapshotVerificationError as error:
            print(f"staged verification error: {error}", file=sys.stderr)
            return 1
        print(f"verified staged tree {result.staged_tree}")
        return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Execute Bootstrap's staged-snapshot command."""
    return StagedSnapshotCommand().run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
