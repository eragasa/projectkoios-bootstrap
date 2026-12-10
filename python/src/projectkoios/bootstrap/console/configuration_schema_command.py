"""Write or verify generated control-console configuration schemas."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from projectkoios.bootstrap.console.config import (
    control_console_configuration_schema_bytes,
    control_console_peer_configuration_schema_bytes,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_ARTIFACTS = {
    Path(
        "specs/json/data-objects/bootstrap/control-console-configuration/"
        "schema/v1/schema.json"
    ): control_console_configuration_schema_bytes,
    Path(
        "specs/json/data-objects/bootstrap/"
        "control-console-peer-configuration/schema/v1/schema.json"
    ): control_console_peer_configuration_schema_bytes,
}


def _write() -> None:
    for relative, generate in _ARTIFACTS.items():
        destination = _REPOSITORY_ROOT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(generate())


def _check() -> None:
    stale: list[str] = []
    for relative, generate in _ARTIFACTS.items():
        destination = _REPOSITORY_ROOT / relative
        if not destination.is_file() or destination.read_bytes() != generate():
            stale.append(relative.as_posix())
    if stale:
        joined = ", ".join(stale)
        raise SystemExit(f"generated configuration schemas are stale: {joined}")


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    parsed = parser.parse_args(arguments)
    if parsed.write:
        _write()
    else:
        _check()


if __name__ == "__main__":
    main()
