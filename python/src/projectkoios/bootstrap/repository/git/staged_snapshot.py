"""Materialize and verify the exact contents of a Git index."""

from __future__ import annotations

import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Protocol

from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    one_line,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)


class StagedSnapshotVerificationError(RuntimeError):
    """The staged repository snapshot could not be verified."""


class SnapshotVerification(Protocol):
    """One named check executed inside a staged repository snapshot."""

    @property
    def label(self) -> str:
        """Return the unique human-readable check identifier."""

    def verify(self, snapshot: Path) -> None:
        """Verify one materialized staged snapshot."""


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

    def verify(self, snapshot: Path) -> None:
        """Execute the command inside a staged snapshot.

        Parameters
        ----------
        snapshot
            Materialized staged tree used as the command working directory.

        Raises
        ------
        StagedSnapshotVerificationError
            If the command cannot complete or returns a nonzero status.
        """
        environment = os.environ.copy()
        environment.update(self.environment)
        try:
            completed = subprocess.run(
                self.arguments,
                cwd=snapshot,
                env=environment,
                check=False,
                timeout=self.timeout_seconds,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise StagedSnapshotVerificationError(
                f"verification command {self.label!r} could not complete"
            ) from error
        if completed.returncode != 0:
            raise StagedSnapshotVerificationError(
                f"verification command {self.label!r} failed "
                f"with exit status {completed.returncode}"
            )


@dataclass(frozen=True)
class ShellSyntaxVerification:
    """Validate every POSIX shell launcher in one staged subtree.

    Parameters
    ----------
    label
        Unique human-readable check identifier.
    relative_root
        Relative staged-snapshot directory searched recursively.
    timeout_seconds
        Positive timeout for each ``/bin/sh -n`` invocation.
    """

    label: str = "shell-syntax"
    relative_root: PurePosixPath = PurePosixPath("scripts")
    timeout_seconds: int = 30

    def __post_init__(self) -> None:
        """Validate the bounded staged-snapshot search.

        Raises
        ------
        StagedSnapshotVerificationError
            If the label, relative root, or timeout is invalid.
        """
        if not self.label:
            raise StagedSnapshotVerificationError(
                "shell syntax label must be nonempty"
            )
        if (
            self.relative_root.is_absolute()
            or not self.relative_root.parts
            or ".." in self.relative_root.parts
        ):
            raise StagedSnapshotVerificationError(
                "shell syntax root must be a bounded relative path"
            )
        if self.timeout_seconds <= 0:
            raise StagedSnapshotVerificationError(
                "shell syntax timeout must be positive"
            )

    def verify(self, snapshot: Path) -> None:
        """Run ``/bin/sh -n`` over discovered shell launchers.

        Parameters
        ----------
        snapshot
            Materialized staged tree containing the configured subtree.

        Raises
        ------
        StagedSnapshotVerificationError
            If the subtree is absent, contains no ``#!/bin/sh`` files, or any
            discovered launcher has invalid shell syntax.
        """
        root = snapshot.joinpath(*self.relative_root.parts)
        if not root.is_dir():
            raise StagedSnapshotVerificationError(
                f"shell syntax root is unavailable: {self.relative_root}"
            )
        launchers = tuple(
            path
            for path in sorted(root.rglob("*"))
            if path.is_file() and self._is_shell_launcher(path)
        )
        if not launchers:
            raise StagedSnapshotVerificationError(
                f"no #!/bin/sh launchers found under {self.relative_root}"
            )
        for launcher in launchers:
            try:
                completed = subprocess.run(
                    ("/bin/sh", "-n", str(launcher)),
                    cwd=snapshot,
                    capture_output=True,
                    check=False,
                    timeout=self.timeout_seconds,
                )
            except (OSError, subprocess.TimeoutExpired) as error:
                raise StagedSnapshotVerificationError(
                    f"shell syntax check could not complete for "
                    f"{launcher.relative_to(snapshot)}"
                ) from error
            if completed.returncode != 0:
                raise StagedSnapshotVerificationError(
                    f"invalid shell syntax: {launcher.relative_to(snapshot)}"
                )

    @staticmethod
    def _is_shell_launcher(path: Path) -> bool:
        try:
            with path.open("rb") as stream:
                return stream.readline().rstrip(b"\r\n") == b"#!/bin/sh"
        except OSError as error:
            raise StagedSnapshotVerificationError(
                f"shell launcher could not be read: {path}"
            ) from error


@dataclass(frozen=True)
class StagedSnapshotVerification:
    """Describe an ordered verification of one repository's Git index.

    Parameters
    ----------
    repository_root
        Absolute canonical path to a local Git worktree root.
    checks
        Nonempty ordered snapshot checks with unique labels.
    """

    repository_root: Path
    checks: tuple[SnapshotVerification, ...]

    def __post_init__(self) -> None:
        """Validate the command sequence before repository access.

        Raises
        ------
        StagedSnapshotVerificationError
            If no checks are supplied or check labels are duplicated.
        """
        if not self.checks:
            raise StagedSnapshotVerificationError(
                "at least one snapshot check is required"
            )
        labels = tuple(check.label for check in self.checks)
        if len(set(labels)) != len(labels):
            raise StagedSnapshotVerificationError(
                "snapshot check labels must be unique"
            )


@dataclass(frozen=True)
class StagedSnapshotVerificationResult:
    """Record successful verification against one staged tree.

    Parameters
    ----------
    staged_tree
        Git tree identifier materialized from the verified index.
    completed_checks
        Ordered labels of checks that completed successfully.
    """

    staged_tree: str
    completed_checks: tuple[str, ...]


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
            worktree = GitRepositoryWorktree.from_canonical_worktree_root(
                verification.repository_root
            )
        except GitRepositoryWorktreeError as error:
            raise StagedSnapshotVerificationError(
                "repository root must be an absolute canonical Git worktree"
            ) from error
        root = worktree.root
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
            self._initialize_snapshot_repository(snapshot, staged_tree)
            for check in verification.checks:
                check.verify(snapshot)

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
            completed_checks=tuple(
                check.label for check in verification.checks
            ),
        )

    def _initialize_snapshot_repository(
        self, snapshot: Path, staged_tree: str
    ) -> None:
        """Give repository-aware checks an exact staged-only Git HEAD."""
        git = GitClient(
            disable_optional_locks=False,
            preserve_global_config=False,
            timeout_seconds=self.git_timeout_seconds,
        )
        try:
            with tempfile.TemporaryDirectory() as template_directory:
                git.run(
                    None,
                    "init",
                    "--quiet",
                    "--initial-branch=staged-snapshot",
                    f"--template={template_directory}",
                    str(snapshot),
                )
            git.run(snapshot, "add", "--all", "--force")
            git.run(
                snapshot,
                "commit",
                "--quiet",
                "--allow-empty",
                "--no-gpg-sign",
                "--no-verify",
                "-m",
                "Exact staged snapshot",
                configuration={
                    "user.name": "Project Koios staged verifier",
                    "user.email": "staged-verifier@example.invalid",
                },
            )
            temporary_tree = self._git_line(
                git, snapshot, "rev-parse", "HEAD^{tree}"
            )
            if temporary_tree != staged_tree:
                raise StagedSnapshotVerificationError(
                    "temporary staged repository tree does not match the index"
                )
        except GitCommandError as error:
            raise StagedSnapshotVerificationError(
                "temporary staged repository could not be initialized"
            ) from error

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
