from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.integrations.git.repository.base import (
    GitRepository,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)
from projectkoios.repository.base import RepositoryWorktree
from projectkoios.serialization.records import BaseTypedRecord


def _repository() -> GitRepository:
    return GitRepository(
        name="repository",
        remote_url="https://example.test/repository.git",
        common_directory=Path("/repo/.git"),
    )


def test__subclass__generic_worktree_and_serialization__uses_foundations() -> (
    None
):
    assert issubclass(GitRepositoryWorktree, RepositoryWorktree)
    assert issubclass(GitRepositoryWorktree, BaseTypedRecord)


def test__from_porcelain_mapping__complete_record__projects_fields() -> None:
    repository = _repository()
    worktree = GitRepositoryWorktree.from_porcelain_mapping(
        repository,
        {
            "worktree": "/repo",
            "HEAD": "a" * 40,
            "branch": "refs/heads/main",
            "locked": "operator hold",
            "future": "preserved",
        },
    )

    assert worktree.repository is repository
    assert worktree.root == Path("/repo")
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
    worktree = GitRepositoryWorktree(
        repository=_repository(),
        root=Path("/repo"),
        head="b" * 40,
        detached=True,
        prunable=True,
        prunable_reason="gitdir file points to non-existent location",
        extra_fields={"future": True},
    )

    assert GitRepositoryWorktree.from_dict(worktree.to_dict()) == worktree
    assert GitRepositoryWorktree.from_json(worktree.to_json()) == worktree


def test__init__extra_fields__copies_input_mapping() -> None:
    supplied: dict[str, str | bool] = {"future": "original"}

    worktree = GitRepositoryWorktree(
        repository=_repository(),
        root=Path("/repo"),
        extra_fields=supplied,
    )
    supplied["future"] = "changed"

    assert worktree.extra_fields == {"future": "original"}


def test__init__conflicting_state__rejects() -> None:
    with pytest.raises(GitRepositoryWorktreeError, match="states conflict"):
        GitRepositoryWorktree(
            repository=_repository(),
            root=Path("/repo"),
            branch_ref="refs/heads/main",
            detached=True,
        )


def test__from_worktree_root__derives_repository_and_common_directory(
    tmp_path: Path,
) -> None:
    root = tmp_path / "projectkoios-example"
    root.mkdir()
    (root / ".git").mkdir()

    worktree = GitRepositoryWorktree.from_worktree_root(root.resolve())

    assert worktree.root == root.resolve()
    assert worktree.repository.name == "projectkoios-example"
    assert worktree.repository.common_directory == (root / ".git").resolve()


def test__from_worktree_root__linked_checkout__uses_shared_common_directory(
    tmp_path: Path,
) -> None:
    primary = tmp_path / "projectkoios"
    common_directory = primary / ".git"
    git_directory = common_directory / "worktrees" / "topic"
    git_directory.mkdir(parents=True)
    (git_directory / "commondir").write_text("../..\n", encoding="utf-8")
    root = tmp_path / "topic"
    root.mkdir()
    (root / ".git").write_text(
        f"gitdir: {git_directory}\n",
        encoding="utf-8",
    )

    worktree = GitRepositoryWorktree.from_worktree_root(root.resolve())

    assert worktree.repository.name == "projectkoios"
    assert worktree.repository.common_directory == common_directory.resolve()


def test__from_canonical_worktree_root__changed_path__rejects(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repository"
    root.mkdir()
    (root / ".git").mkdir()
    alias = root / ".." / root.name

    with pytest.raises(GitRepositoryWorktreeError, match="must be canonical"):
        GitRepositoryWorktree.from_canonical_worktree_root(alias)


def test__from_worktree_root__relative_or_unmarked__rejects(
    tmp_path: Path,
) -> None:
    with pytest.raises(GitRepositoryWorktreeError, match="absolute"):
        GitRepositoryWorktree.from_worktree_root(Path("relative/repository"))

    root = tmp_path / "unmarked"
    root.mkdir()
    with pytest.raises(GitRepositoryWorktreeError, match="Git worktree"):
        GitRepositoryWorktree.from_worktree_root(root)
