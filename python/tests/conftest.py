"""Shared test-process environment for repository script execution."""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest


@pytest.fixture(scope="session", autouse=True)
def activated_python_path() -> Iterator[None]:
    """Expose the active test interpreter to executable script shebangs."""
    previous = os.environ.get("PATH", "")
    interpreter_directory = str(Path(sys.executable).parent)
    os.environ["PATH"] = os.pathsep.join(
        value for value in (interpreter_directory, previous) if value
    )
    try:
        yield
    finally:
        os.environ["PATH"] = previous
