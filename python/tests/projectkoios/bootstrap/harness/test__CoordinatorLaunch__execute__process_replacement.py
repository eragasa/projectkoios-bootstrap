from __future__ import annotations

from pathlib import Path

import pytest
from projectkoios.bootstrap.harness import coordinator_startup
from projectkoios.bootstrap.harness.coordinator_startup import CoordinatorLaunch


def test__validated_launch__changes_directory_then_executes_pi(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[object, ...]] = []
    launch = CoordinatorLaunch(
        repository_root=tmp_path,
        executable="/test/bin/pi",
        argv=("/test/bin/pi", "--", "prompt"),
    )
    monkeypatch.setattr(
        coordinator_startup.os,
        "chdir",
        lambda path: calls.append(("chdir", path)),
    )
    monkeypatch.setattr(
        coordinator_startup.os,
        "execv",
        lambda executable, argv: calls.append(
            ("execv", executable, tuple(argv))
        ),
    )

    launch.execute()

    assert calls == [
        ("chdir", tmp_path),
        ("execv", "/test/bin/pi", ("/test/bin/pi", "--", "prompt")),
    ]
