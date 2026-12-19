"""Repository-aware fixtures for Python test-layout verification."""

from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def repository_root(pytestconfig: pytest.Config) -> Path:
    """Return the active Bootstrap checkout root from pytest configuration.

    Parameters
    ----------
    pytestconfig
        Pytest configuration whose root path is the repository's ``python``
        project directory under the maintained command.

    Returns
    -------
    Path
        Canonical Bootstrap checkout root.
    """
    return Path(pytestconfig.rootpath).parent.resolve(strict=True)
