from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest
from projectkoios.bootstrap.console.collaboration import (
    CollaborationError,
    IntercomRosterSource,
    PiIntercomRosterSource,
    PublicIntercomSession,
    PythonCollaborationApplication,
    parse_public_intercom_roster,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)
from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)


class FakeRoster(IntercomRosterSource):
    def __init__(
        self,
        sessions: tuple[PublicIntercomSession, ...] = (),
        *,
        unavailable: bool = False,
    ) -> None:
        self._sessions = sessions
        self._unavailable = unavailable

    def sessions(self) -> tuple[PublicIntercomSession, ...]:
        if self._unavailable:
            raise CollaborationError("unavailable")
        return self._sessions


class FakeGit:
    def __init__(self, *, fail: bool = False) -> None:
        self._fail = fail

    def run(self, _repository: object, *arguments: str, **_kwargs: object):
        if self._fail:
            raise GitCommandError("injected failure")
        operation = tuple(arguments)
        if operation == ("rev-parse", "--abbrev-ref", "HEAD"):
            payload = b"feature/peer\n"
        elif operation == ("rev-parse", "HEAD"):
            payload = b"a" * 40 + b"\n"
        elif operation == ("status", "--porcelain=v1", "-z"):
            payload = b" M README.md\x00"
        else:
            raise AssertionError(operation)
        return subprocess.CompletedProcess(
            args=["git", *arguments],
            returncode=0,
            stdout=payload,
            stderr=b"",
        )


def _workspace():
    return RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)


def test__PythonCollaborationApplication__projects_path_free_evidence() -> None:
    workspace = _workspace()
    repository_name = workspace.worktree.repository.name
    roster = FakeRoster(
        (
            PublicIntercomSession(
                session_id="2",
                name=f"{repository_name}:z-task",
                model="fixture",
                status="idle",
                cwd=str(workspace.worktree.root),
            ),
            PublicIntercomSession(
                session_id="1",
                name=f"{repository_name}:a-task",
                model="fixture",
                status="thinking",
                cwd=str(workspace.worktree.root),
            ),
            PublicIntercomSession(
                session_id="3",
                name="other:task",
                model="fixture",
                status="idle",
                cwd=str(workspace.worktree.root.parent),
            ),
        )
    )
    application = PythonCollaborationApplication(
        workspace=workspace,
        roster=roster,
        git=cast(GitClient, FakeGit()),
    )

    snapshot = application.snapshot()

    assert snapshot["repository"] == {
        "branch": "feature/peer",
        "head": "a" * 40,
        "dirty": True,
    }
    sessions = cast(list[dict[str, object]], snapshot["sessions"])
    assert [session["id"] for session in sessions] == ["1", "2"]
    assert [session["currentTask"] for session in sessions] == [
        "a-task",
        "z-task",
    ]
    assert str(workspace.worktree.root) not in json.dumps(snapshot)


def test__PythonCollaborationApplication__bounds_unavailable_intercom() -> None:
    application = PythonCollaborationApplication(
        workspace=_workspace(),
        roster=FakeRoster(unavailable=True),
        git=cast(GitClient, FakeGit()),
    )

    snapshot = application.snapshot()

    assert snapshot["sessions"] == []
    assert snapshot["sessionEvidence"] == {
        "state": "unavailable",
        "reason": "pi-intercom is unavailable",
    }


def test__PythonCollaborationApplication__fails_closed_on_git_error() -> None:
    application = PythonCollaborationApplication(
        workspace=_workspace(),
        roster=FakeRoster(),
        git=cast(GitClient, FakeGit(fail=True)),
    )

    with pytest.raises(CollaborationError, match="repository evidence"):
        application.snapshot()


def test__PiIntercomRosterSource__terminates_oversized_stderr(
    tmp_path: Path,
) -> None:
    command = tmp_path / "pi-intercom"
    command.write_text(
        "\n".join(
            [
                f"#!{sys.executable}",
                "import sys, time",
                "sys.stderr.buffer.write(b'x' * (128 * 1024))",
                "sys.stderr.buffer.flush()",
                "time.sleep(10)",
            ]
        )
        + "\n"
    )
    command.chmod(0o755)
    source = PiIntercomRosterSource(
        environment={
            **os.environ,
            "PI_INTERCOM_BIN": str(command),
        }
    )

    with pytest.raises(CollaborationError, match="unavailable") as captured:
        source.sessions()

    assert captured.value.__cause__ is not None
    assert "stderr exceeded" in str(captured.value.__cause__)


def test__parse_public_intercom_roster__is_strict() -> None:
    payload = json.dumps(
        {
            "ok": True,
            "sessions": [
                {
                    "id": "session",
                    "name": "repository:task",
                    "model": "fixture",
                    "status": "idle",
                    "cwd": "/repository",
                }
            ],
        }
    )

    sessions = parse_public_intercom_roster(payload)

    assert sessions[0].session_id == "session"
    with pytest.raises(CollaborationError, match="repeats"):
        parse_public_intercom_roster('{"ok":true,"ok":true,"sessions":[]}')
