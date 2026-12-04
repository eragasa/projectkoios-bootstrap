from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.integrations.git.repository.base import (
    GitRepository,
    GitRepositoryError,
)
from projectkoios.repository.base import Repository


def test__subclass__generic_repository__preserves_logical_identity() -> None:
    repository = GitRepository(
        name="projectkoios",
        remote_url="https://github.com/eragasa/projectkoios.git",
        common_directory=Path("/repo/.git"),
    )

    assert isinstance(repository, Repository)
    assert repository.name == "projectkoios"
    assert repository.remote_url is not None
    assert repository.common_directory == Path("/repo/.git")
    assert not hasattr(repository, "github_repository")


def test__init__relative_common_directory__rejects() -> None:
    with pytest.raises(GitRepositoryError, match="absolute"):
        GitRepository(
            name="projectkoios",
            common_directory=Path("repo/.git"),
        )
