"""Materialize and verify the exact contents of a Git index."""

from __future__ import annotations

import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    one_line,
)
from projectkoios.bootstrap.repository.base import Repository, RepositoryError


class StagedSnapshotVerificationError(RuntimeError):
    """The staged repository snapshot could not be verified."""


@dataclass(frozen=True)
class VerificationCommand:
    """Describe one command executed inside a staged snapshot.

    Parameters
    ----------
    label
        Unique human-readable command identifier used in evidence and errors.
    arguments
        Nonempty executable and argument vector.
    environment
        Environment values added to the inherited process environment.
    timeout_seconds
        Positive command timeout.
    """

    label: str
    arguments: tuple[str, ...]
    environment: tuple[tuple[str, str], ...] = ()
    timeout_seconds: int = 300

    def __post_init__(self) -> None:
        """Validate command identity and bounded execution inputs.

        Raises
        ------
        StagedSnapshotVerificationError
            If a required value is empty, duplicated, or not positive.
        """
        if not self.label:
            raise StagedSnapshotVerificationError(
                "command label must be nonempty"
            )
        if not self.arguments or not self.arguments[0]:
            raise StagedSnapshotVerificationError(
                "command arguments must identify an executable"
            )
        if self.timeout_seconds <= 0:
            raise StagedSnapshotVerificationError(
                "command timeout must be positive"
            )
        names = tuple(name for name, _value in self.environment)
        if any(not name for name in names) or len(set(names)) != len(names):
            raise StagedSnapshotVerificationError(
                "command environment names must be nonempty and unique"
            )


@dataclass(frozen=True)
class StagedSnapshotVerification:
    """Describe an ordered verification of one repository's Git index.

    Parameters
    ----------
    repository_root
        Absolute canonical path to a local Git worktree root.
    commands
        Nonempty ordered commands with unique labels.
    """

    repository_root: Path
    commands: tuple[VerificationCommand, ...]

    def __post_init__(self) -> None:
        """Validate the command sequence before repository access.

        Raises
        ------
        StagedSnapshotVerificationError
            If no commands are supplied or command labels are duplicated.
        """
        if not self.commands:
            raise StagedSnapshotVerificationError(
                "at least one verification command is required"
            )
        labels = tuple(command.label for command in self.commands)
        if len(set(labels)) != len(labels):
            raise StagedSnapshotVerificationError(
                "verification command labels must be unique"
            )


@dataclass(frozen=True)
class StagedSnapshotVerificationResult:
    """Record successful verification against one staged tree.

    Parameters
    ----------
    staged_tree
        Git tree identifier materialized from the verified index.
    completed_commands
        Ordered labels of commands that completed successfully.
    """

    staged_tree: str
    completed_commands: tuple[str, ...]


@dataclass(frozen=True)
class StagedSnapshotVerifier:
    """Run explicit checks against a temporary checkout of the Git index.

    Parameters
    ----------
    git_timeout_seconds
        Positive timeout passed to each internal Git command.
    """

    git_timeout_seconds: int = 30

    def __post_init__(self) -> None:
        """Validate the internal Git timeout.

        Raises
        ------
        StagedSnapshotVerificationError
            If the Git timeout is not positive.
        """
        if self.git_timeout_seconds <= 0:
            raise StagedSnapshotVerificationError(
                "Git command timeout must be positive"
            )

    def verify(
        self,
        verification: StagedSnapshotVerification,
    ) -> StagedSnapshotVerificationResult:
        """Verify commands against the exact current index contents.

        Parameters
        ----------
        verification
            Repository identity and ordered commands to execute.

        Returns
        -------
        StagedSnapshotVerificationResult
            Staged tree identifier and completed command labels.

        Raises
        ------
        StagedSnapshotVerificationError
            If the repository, Git evidence, command execution, or final index
            consistency check fails.

        Notes
        -----
        The method creates and removes a temporary checkout. It does not copy
        unstaged or untracked repository content into that checkout.
        """
        try:
            repository = Repository.from_canonical_worktree_root(
                verification.repository_root
            )
        except RepositoryError as error:
            raise StagedSnapshotVerificationError(
                "repository root must be an absolute canonical Git worktree"
            ) from error
        root = repository.root
        git = GitClient(
            disable_optional_locks=False,
            preserve_global_config=False,
            timeout_seconds=self.git_timeout_seconds,
        )
        observed_root = Path(
            self._git_line(git, root, "rev-parse", "--show-toplevel")
        ).resolve()
        if observed_root != root:
            raise StagedSnapshotVerificationError(
                f"repository root is not a Git worktree root: {root}"
            )

        staged_tree = self._git_line(git, root, "write-tree")
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory)
            self._git_line(
                git,
                root,
                "checkout-index",
                "--all",
                f"--prefix={snapshot}{os.sep}",
            )
            for command in verification.commands:
                environment = os.environ.copy()
                environment.update(command.environment)
                try:
                    completed = subprocess.run(
                        command.arguments,
                        cwd=snapshot,
                        env=environment,
                        check=False,
                        timeout=command.timeout_seconds,
                    )
                except (OSError, subprocess.TimeoutExpired) as error:
                    raise StagedSnapshotVerificationError(
                        f"verification command {command.label!r} "
                        "could not complete"
                    ) from error
                if completed.returncode != 0:
                    raise StagedSnapshotVerificationError(
                        f"verification command {command.label!r} failed "
                        f"with exit status {completed.returncode}"
                    )

        observed_tree = self._git_line(git, root, "write-tree")
        if observed_tree != staged_tree:
            raise StagedSnapshotVerificationError(
                "the Git index changed during staged verification"
            )
        try:
            git.run(root, "diff", "--cached", "--check")
        except GitCommandError as error:
            raise StagedSnapshotVerificationError(str(error)) from error
        return StagedSnapshotVerificationResult(
            staged_tree=staged_tree,
            completed_commands=tuple(
                command.label for command in verification.commands
            ),
        )

    @staticmethod
    def _git_line(
        git: GitClient,
        root: Path,
        *arguments: str,
    ) -> str:
        try:
            result = git.run(root, *arguments)
            return one_line(result)
        except GitCommandError as error:
            raise StagedSnapshotVerificationError(str(error)) from error
