"""Decoder object for Git worktree porcelain output."""

from __future__ import annotations

import os
from collections.abc import Iterator
from dataclasses import dataclass

from projectkoios.bootstrap.integrations.git.repository.base import (
    GitRepository,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)


class GitWorktreePorcelainError(ValueError):
    """Git worktree porcelain bytes could not form valid worktrees."""


@dataclass(frozen=True, slots=True)
class GitWorktreePorcelain:
    """Hold ordered worktrees decoded from Git porcelain output.

    Parameters
    ----------
    worktrees
        Nonempty ordered worktree objects.

    Raises
    ------
    GitWorktreePorcelainError
        If no worktrees are supplied.
    """

    worktrees: tuple[GitRepositoryWorktree, ...]

    def __post_init__(self) -> None:
        """Enforce the nonempty decoded-worktree invariant.

        Raises
        ------
        GitWorktreePorcelainError
            If :attr:`worktrees` is empty.
        """
        if not self.worktrees:
            raise GitWorktreePorcelainError(
                "Git reported no registered worktrees"
            )

    @classmethod
    def from_bytes(
        cls,
        payload: bytes,
        *,
        repository: GitRepository,
    ) -> GitWorktreePorcelain:
        """Decode NUL-delimited Git worktree porcelain bytes.

        Parameters
        ----------
        payload
            Bytes emitted by ``git worktree list --porcelain -z``.

        Returns
        -------
        GitWorktreePorcelain
            Ordered serializable worktree objects.

        Raises
        ------
        TypeError
            If ``payload`` is not built-in bytes.
        GitWorktreePorcelainError
            If a record repeats a field, contains invalid worktree metadata,
            or the payload contains no records.
        """
        if type(payload) is not bytes:
            raise TypeError("payload must be built-in bytes")
        if not isinstance(repository, GitRepository):
            raise TypeError("repository must be a GitRepository")
        records: list[dict[str, str | bool]] = []
        current: dict[str, str | bool] = {}
        for field in payload.split(b"\0"):
            if not field:
                if current:
                    records.append(current)
                    current = {}
                continue
            key, separator, value = field.partition(b" ")
            name = os.fsdecode(key)
            parsed: str | bool = os.fsdecode(value) if separator else True
            if name in current:
                raise GitWorktreePorcelainError(
                    f"duplicate worktree metadata field: {name}"
                )
            current[name] = parsed
        if current:
            records.append(current)
        try:
            worktrees = tuple(
                GitRepositoryWorktree.from_porcelain_mapping(
                    repository,
                    record,
                )
                for record in records
            )
        except (TypeError, GitRepositoryWorktreeError) as error:
            raise GitWorktreePorcelainError(str(error)) from error
        return cls(worktrees=worktrees)

    def __iter__(self) -> Iterator[GitRepositoryWorktree]:
        """Iterate over worktrees in Git output order.

        Returns
        -------
        Iterator[GitRepositoryWorktree]
            Iterator over immutable worktree objects.
        """
        return iter(self.worktrees)

    def __len__(self) -> int:
        """Return the number of decoded worktrees.

        Returns
        -------
        int
            Number of objects in :attr:`worktrees`.
        """
        return len(self.worktrees)
