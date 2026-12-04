from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.repository.base import (
    Repository,
    RepositoryError,
)


def test_resolves_canonical_git_worktree_identity(tmp_path: Path) -> None:
    root = tmp_path / "projectkoios-example"
    root.mkdir()
    (root / ".git").write_text("gitdir: /test/gitdir\n", encoding="utf-8")

    repository = Repository.from_worktree_root(root.resolve())

    assert repository.root == root.resolve()
    assert repository.name == "projectkoios-example"


def test_rejects_relative_or_unmarked_roots(tmp_path: Path) -> None:
    with pytest.raises(RepositoryError, match="absolute"):
        Repository.from_worktree_root(Path("relative/repository"))

    root = tmp_path / "unmarked"
    root.mkdir()
    with pytest.raises(RepositoryError, match="Git worktree"):
        Repository.from_worktree_root(root)
