"""Immutable object representation of Git worktree porcelain output."""

from __future__ import annotations

import os
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from types import MappingProxyType


class GitWorktreePorcelainError(ValueError):
    """Git worktree porcelain bytes could not form valid records."""


@dataclass(frozen=True, slots=True)
class GitWorktreePorcelain:
    """Immutable records parsed from Git worktree porcelain output.

    Parameters
    ----------
    records
        Nonempty worktree records. Each record is copied into an immutable
        mapping during construction.

    Raises
    ------
    GitWorktreePorcelainError
        If no worktree records are supplied.
    """

    records: tuple[Mapping[str, str | bool], ...]

    def __post_init__(self) -> None:
        """Copy records into immutable mappings and enforce nonempty input.

        Raises
        ------
        GitWorktreePorcelainError
            If :attr:`records` is empty.
        """
        if not self.records:
            raise GitWorktreePorcelainError(
                "Git reported no registered worktrees"
            )
        immutable = tuple(
            MappingProxyType(dict(record)) for record in self.records
        )
        object.__setattr__(self, "records", immutable)

    @classmethod
    def from_bytes(cls, payload: bytes) -> GitWorktreePorcelain:
        """Parse NUL-delimited ``git worktree`` porcelain bytes.

        Parameters
        ----------
        payload
            Bytes emitted by ``git worktree list --porcelain -z``.

        Returns
        -------
        GitWorktreePorcelain
            Immutable ordered worktree records.

        Raises
        ------
        GitWorktreePorcelainError
            If a record repeats a field or the payload contains no records.
        """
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
        return cls(records=tuple(records))

    def __iter__(self) -> Iterator[Mapping[str, str | bool]]:
        """Iterate over worktree records in Git output order.

        Returns
        -------
        Iterator[Mapping[str, str | bool]]
            Iterator over immutable record mappings.
        """
        return iter(self.records)

    def __len__(self) -> int:
        """Return the number of parsed worktree records.

        Returns
        -------
        int
            Number of records in :attr:`records`.
        """
        return len(self.records)
