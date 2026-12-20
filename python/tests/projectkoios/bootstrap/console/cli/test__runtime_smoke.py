from __future__ import annotations

import json
from pathlib import Path

from projectkoios.bootstrap.console.cli import runtime_smoke


def test__runtime_smoke__main__prints_canonical_evidence(
    monkeypatch,
    capsys,
) -> None:
    evidence = {
        "schema": "projectkoios.bootstrap.control-console-runtime-smoke:1",
        "outcome": "passed",
        "sourceHead": "a" * 40,
        "fixtureHead": "a" * 40,
        "sessionId": "session-1",
        "providerPrompted": False,
    }

    class FakeSmoke:
        def __init__(self, repository_root: Path) -> None:
            assert repository_root == runtime_smoke._REPOSITORY_ROOT

        def run(self) -> dict[str, object]:
            return evidence

    monkeypatch.setattr(runtime_smoke, "ControlConsoleRuntimeSmoke", FakeSmoke)

    assert runtime_smoke.main() == 0
    assert json.loads(capsys.readouterr().out) == evidence
