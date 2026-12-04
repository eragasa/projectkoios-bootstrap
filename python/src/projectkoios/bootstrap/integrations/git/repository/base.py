"""Git-specific repository identity."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from projectkoios.repository.base import Repository


class GitRepositoryError(ValueError):
    """Git repository identity data is invalid."""


@dataclass(frozen=True, slots=True)
class GitRepository(Repository):
    """Identify one logical Git repository and its common Git directory.

    Parameters
    ----------
    name
        Logical repository name inherited from :class:`Repository`.
    remote_url
        Optional repository URL inherited from :class:`Repository`.
    common_directory
        Absolute Git common directory shared by the repository's worktrees.

    Notes
    -----
    GitHub identity and a configured remote name are deliberately not part of
    this object. They belong to the GitHub integration and an explicit Git
    operation respectively.
    """

    common_directory: Path = field(kw_only=True)

    def __post_init__(self) -> None:
        """Validate the bounded Git-specific identity fields."""
        if type(self.name) is not str or not self.name:
            raise GitRepositoryError("repository name must be nonempty text")
        if self.remote_url is not None and type(self.remote_url) is not str:
            raise TypeError("remote_url must be a built-in string or null")
        if not isinstance(self.common_directory, Path):
            raise TypeError("common_directory must be a pathlib Path")
        if not self.common_directory.is_absolute():
            raise GitRepositoryError(
                "Git common directory must be an absolute path"
            )
