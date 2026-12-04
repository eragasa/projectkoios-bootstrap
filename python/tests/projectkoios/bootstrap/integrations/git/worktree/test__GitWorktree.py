from __future__ import annotations

import pytest
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitWorktree,
    GitWorktreeError,
)
from projectkoios.serialization.records import BaseTypedRecord


def test__subclass__serialization__uses_projectkoios_typed_record() -> None:
    assert issubclass(GitWorktree, BaseTypedRecord)


def test__from_porcelain_mapping__complete_record__projects_fields() -> None:
    worktree = GitWorktree.from_porcelain_mapping(
        {
            "worktree": "/repo",
            "HEAD": "a" * 40,
            "branch": "refs/heads/main",
            "locked": "operator hold",
            "future": "preserved",
        }
    )

    assert worktree.path == "/repo"
    assert worktree.head == "a" * 40
    assert worktree.branch_ref == "refs/heads/main"
    assert worktree.locked is True
    assert worktree.locked_reason == "operator hold"
    assert worktree.extra_fields == {"future": "preserved"}
    assert worktree.to_porcelain_mapping() == {
        "HEAD": "a" * 40,
        "branch": "refs/heads/main",
        "future": "preserved",
        "locked": "operator hold",
        "worktree": "/repo",
    }


def test__serialization__canonical_json__round_trips() -> None:
    worktree = GitWorktree(
        path="/repo",
        head="b" * 40,
        detached=True,
        prunable=True,
        prunable_reason="gitdir file points to non-existent location",
        extra_fields={"future": True},
    )

    assert GitWorktree.from_dict(worktree.to_dict()) == worktree
    assert GitWorktree.from_json(worktree.to_json()) == worktree


def test__init__extra_fields__copies_input_mapping() -> None:
    supplied: dict[str, str | bool] = {"future": "original"}

    worktree = GitWorktree(path="/repo", extra_fields=supplied)
    supplied["future"] = "changed"

    assert worktree.extra_fields == {"future": "original"}


def test__init__conflicting_state__rejects() -> None:
    with pytest.raises(GitWorktreeError, match="states conflict"):
        GitWorktree(
            path="/repo",
            branch_ref="refs/heads/main",
            detached=True,
        )
