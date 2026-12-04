from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.repository.base import (
    Repository,
    RepositoryError,
)


def test__from_worktree_root__canonical_identity__resolves(
    tmp_path: Path,
) -> None:
    root = tmp_path / "projectkoios-example"
    root.mkdir()
    (root / ".git").write_text("gitdir: /test/gitdir\n", encoding="utf-8")

    repository = Repository.from_worktree_root(root.resolve())

    assert repository.root == root.resolve()
    assert repository.name == "projectkoios-example"


def test__init__noncanonical_root__rejects(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repository"
    root.mkdir()
    (root / ".git").mkdir()
    alias = root / ".." / root.name

    with pytest.raises(RepositoryError, match="must be canonical"):
        Repository(root=alias)


def test__from_canonical_worktree_root__changed_path__rejects(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repository"
    root.mkdir()
    (root / ".git").mkdir()
    alias = root / ".." / root.name

    with pytest.raises(RepositoryError, match="must be canonical"):
        Repository.from_canonical_worktree_root(alias)

    repository = Repository.from_canonical_worktree_root(root.resolve())
    assert repository.root == root.resolve()


def test__from_worktree_root__relative_or_unmarked__rejects(
    tmp_path: Path,
) -> None:
    with pytest.raises(RepositoryError, match="absolute"):
        Repository.from_worktree_root(Path("relative/repository"))

    root = tmp_path / "unmarked"
    root.mkdir()
    with pytest.raises(RepositoryError, match="Git worktree"):
        Repository.from_worktree_root(root)
