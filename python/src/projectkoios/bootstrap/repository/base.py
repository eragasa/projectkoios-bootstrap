"""Canonical local repository identity."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class RepositoryError(ValueError):
    """Error raised when a local Git worktree root is invalid."""


@dataclass(frozen=True, slots=True)
class Repository:
    """A local Git worktree identified by its canonical root path.

    Parameters
    ----------
    root
        Absolute, canonical path to the Git worktree root.

    Notes
    -----
    This object describes only the local worktree path. It does not describe a
    remote, branch, task, or permission to change the repository.
    """

    root: Path

    @classmethod
    def from_worktree_root(cls, root: Path) -> Repository:
        """Create a repository from an absolute Git worktree root.

        Parameters
        ----------
        root
            Absolute path expected to identify a local Git worktree root.

        Returns
        -------
        Repository
            Repository with a canonical resolved root path.

        Raises
        ------
        RepositoryError
            If ``root`` is relative, cannot be resolved, is not a directory,
            or does not contain a Git worktree marker.

        Notes
        -----
        The method accepts either a ``.git`` directory or worktree ``.git``
        file. It does not execute Git or inspect repository content.
        """
        if not root.is_absolute():
            raise RepositoryError("repository root must be an absolute path")
        try:
            canonical = root.resolve(strict=True)
        except OSError as error:
            raise RepositoryError(
                f"repository root could not be resolved: {error}"
            ) from error
        if not canonical.is_dir():
            raise RepositoryError("repository root must be a directory")
        if not (canonical / ".git").exists():
            raise RepositoryError("repository root is not a Git worktree")
        return cls(root=canonical)

    @property
    def name(self) -> str:
        """Return the worktree directory name.

        Returns
        -------
        str
            Final path component of :attr:`root`.
        """
        return self.root.name
