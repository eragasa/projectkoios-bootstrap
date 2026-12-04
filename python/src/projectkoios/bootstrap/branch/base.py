from __future__ import annotations

import re
from dataclasses import dataclass

from projectkoios.bootstrap.integrations.git.repository.base import (
    GitRepository,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
)

_COMMIT_ID = re.compile(r"^[0-9a-f]{40}$")


@dataclass(frozen=True)
class GitBranch:
    """Immutable branch name and exact commit identity."""

    name: str
    commit: str

    def __post_init__(self) -> None:
        if not self.name or self.name.startswith("-"):
            raise ValueError(
                "branch name must be nonempty and not start with '-'"
            )
        if not _COMMIT_ID.fullmatch(self.commit):
            raise ValueError("branch commit must be a full lowercase 40-hex ID")


class GitMainBranch(GitBranch):
    """The fixed long-lived main branch."""

    def __init__(self, commit: str) -> None:
        super().__init__(name="main", commit=commit)


class GitDevBranch(GitBranch):
    """The fixed long-lived development branch."""

    def __init__(self, commit: str) -> None:
        super().__init__(name="dev", commit=commit)


class GitReleaseBranch(GitBranch):
    """The fixed long-lived release branch."""

    def __init__(self, commit: str) -> None:
        super().__init__(name="release", commit=commit)


@dataclass(frozen=True)
class GitFeatureBranch(GitBranch):
    """A feature branch rooted in main or dev."""

    base: GitMainBranch | GitDevBranch

    def __post_init__(self) -> None:
        super().__post_init__()
        if not isinstance(self.base, (GitMainBranch, GitDevBranch)):
            raise ValueError("feature branch base must be main or dev")
        if self.name in {"main", "dev", "release"}:
            raise ValueError(
                "feature branch name conflicts with a long-lived branch"
            )


@dataclass(frozen=True)
class GitBranchChange:
    """Repository, worktree, host identity, and branch change inputs."""

    repository: GitRepository
    worktree: GitRepositoryWorktree
    remote: str
    github_repository: str
    source: GitBranch
    target: GitBranch

    def __post_init__(self) -> None:
        if self.worktree.repository != self.repository:
            raise ValueError("worktree must belong to repository")
