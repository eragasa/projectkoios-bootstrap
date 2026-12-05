"""Repository entry point for configured structured-document rendering."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def _main() -> int:
    """Run with the configured repository Python environment."""
    try:
        from projectkoios.bootstrap.documents.rendering import main
    except ModuleNotFoundError as error:
        if not (error.name or "").startswith("projectkoios"):
            raise
        repository_root = Path(__file__).resolve().parents[1]
        python = repository_root / "python/.venv/bin/python3.14"
        if not python.is_file():
            print(
                "error: configured Python environment is unavailable",
                file=sys.stderr,
            )
            return 1
        if Path(sys.prefix).resolve() == python.parents[1].resolve():
            print(
                "error: configured Python lacks Project Koios document support",
                file=sys.stderr,
            )
            return 1
        os.execv(
            python,
            [str(python), "-m", "tools.render_documents", *sys.argv[1:]],
        )
        raise AssertionError("process replacement returned")
    return main(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(_main())
