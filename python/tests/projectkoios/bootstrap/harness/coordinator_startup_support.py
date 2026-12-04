from __future__ import annotations

from pathlib import Path


def coordinator_repository_root(tmp_path: Path) -> Path:
    """Create the repository markers required by coordinator startup tests."""
    (tmp_path / "maps").mkdir(parents=True)
    (tmp_path / "AGENTS.md").write_text(
        "# Test instructions\n",
        encoding="utf-8",
    )
    (tmp_path / "maps/repositories.md").write_text(
        "# Test repository map\n",
        encoding="utf-8",
    )
    return tmp_path
