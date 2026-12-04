"""Shared test-process environment for repository script execution."""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest


@pytest.fixture(scope="session", autouse=True)
def activated_python_path() -> Iterator[None]:
    """Expose the active test interpreter to repository wrappers."""
    previous_path = os.environ.get("PATH", "")
    previous_python = os.environ.get("PROJECTKOIOS_BOOTSTRAP_PYTHON")
    interpreter_directory = str(Path(sys.executable).parent)
    os.environ["PATH"] = os.pathsep.join(
        value for value in (interpreter_directory, previous_path) if value
    )
    os.environ["PROJECTKOIOS_BOOTSTRAP_PYTHON"] = sys.executable
    try:
        yield
    finally:
        os.environ["PATH"] = previous_path
        if previous_python is None:
            os.environ.pop("PROJECTKOIOS_BOOTSTRAP_PYTHON", None)
        else:
            os.environ["PROJECTKOIOS_BOOTSTRAP_PYTHON"] = previous_python
