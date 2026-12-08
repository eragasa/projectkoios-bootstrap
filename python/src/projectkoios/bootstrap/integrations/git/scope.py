"""Pin the exact repository metadata used by read-only Git evidence."""

from __future__ import annotations

import hashlib
import os
import stat
from dataclasses import dataclass
from pathlib import Path

_GIT_MARKER_MAX_BYTES = 4_096


class GitScopeError(RuntimeError):
    """The pinned Git worktree or metadata scope is invalid or changed."""


@dataclass(frozen=True, slots=True)
class RepositoryGitScope:
    """Pin the exact Git metadata and worktree used by read-only commands."""

    worktree: Path
    worktree_identity: tuple[int, int]
    marker_identity: tuple[int, int, int]
    marker_digest: str | None
    git_directory: Path
    git_directory_identity: tuple[int, int]

    @classmethod
    def capture(cls, worktree: Path) -> RepositoryGitScope:
        """Resolve one no-follow Git scope without invoking Git."""
        try:
            canonical = worktree.resolve(strict=True)
            worktree_metadata = canonical.lstat()
            if not stat.S_ISDIR(worktree_metadata.st_mode):
                raise OSError("worktree is not a directory")
            marker = canonical / ".git"
            marker_metadata = marker.lstat()
            marker_identity = (
                marker_metadata.st_dev,
                marker_metadata.st_ino,
                stat.S_IFMT(marker_metadata.st_mode),
            )
            marker_digest: str | None
            if stat.S_ISDIR(marker_metadata.st_mode):
                git_directory = marker.resolve(strict=True)
                marker_digest = None
            elif stat.S_ISREG(marker_metadata.st_mode):
                payload = cls._read_marker(marker, marker_identity)
                marker_digest = hashlib.sha256(payload).hexdigest()
                try:
                    line = payload.decode("utf-8", errors="strict").strip()
                except UnicodeDecodeError as error:
                    raise OSError("Git marker is not UTF-8") from error
                prefix = "gitdir: "
                if not line.startswith(prefix) or not line[len(prefix) :]:
                    raise OSError("Git marker is malformed")
                supplied = Path(line[len(prefix) :])
                git_directory = (
                    supplied
                    if supplied.is_absolute()
                    else marker.parent / supplied
                ).resolve(strict=True)
            else:
                raise OSError("Git marker has an unsupported type")
            git_metadata = git_directory.lstat()
            if not stat.S_ISDIR(git_metadata.st_mode):
                raise OSError("Git directory is unavailable")
            return cls(
                worktree=canonical,
                worktree_identity=(
                    worktree_metadata.st_dev,
                    worktree_metadata.st_ino,
                ),
                marker_identity=marker_identity,
                marker_digest=marker_digest,
                git_directory=git_directory,
                git_directory_identity=(
                    git_metadata.st_dev,
                    git_metadata.st_ino,
                ),
            )
        except (OSError, UnicodeError) as error:
            raise GitScopeError("repository Git scope is invalid") from error

    @staticmethod
    def _read_marker(
        marker: Path,
        expected_identity: tuple[int, int, int],
    ) -> bytes:
        descriptor = os.open(
            marker,
            os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0),
        )
        try:
            metadata = os.fstat(descriptor)
            identity = (
                metadata.st_dev,
                metadata.st_ino,
                stat.S_IFMT(metadata.st_mode),
            )
            if identity != expected_identity or not stat.S_ISREG(
                metadata.st_mode
            ):
                raise OSError("Git marker changed")
            with os.fdopen(descriptor, "rb", closefd=False) as stream:
                payload = stream.read(_GIT_MARKER_MAX_BYTES + 1)
            if len(payload) > _GIT_MARKER_MAX_BYTES:
                raise OSError("Git marker is oversized")
            return payload
        finally:
            os.close(descriptor)

    def command_prefix(self) -> tuple[str, str]:
        """Return explicit Git globals that override repository redirection."""
        return (
            f"--git-dir={self.git_directory}",
            f"--work-tree={self.worktree}",
        )

    def require_current(self) -> None:
        """Reject Git marker, directory, or worktree identity changes."""
        if type(self).capture(self.worktree) != self:
            raise GitScopeError("repository Git scope changed")


__all__ = ["GitScopeError", "RepositoryGitScope"]
