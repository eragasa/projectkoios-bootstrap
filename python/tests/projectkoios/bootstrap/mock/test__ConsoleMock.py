from __future__ import annotations

import threading
from typing import cast

import pytest
from projectkoios.bootstrap.bridge.stdio import BridgeError
from projectkoios.bootstrap.console.collaboration import (
    CollaborationError,
    PublicIntercomSession,
)
from projectkoios.bootstrap.console.task_management import (
    TaskNotFoundError,
    TaskValidationError,
)
from projectkoios.bootstrap.integrations.git.client import GitCommandError
from projectkoios.bootstrap.mock import (
    FakeBridgeProcess,
    FakeCollaborationApplication,
    FakeControlConsolePeer,
    FakeGitClient,
    FakeIntercomRosterSource,
    FakePiToolApplication,
    FakeTaskManagementApplication,
)


def test__FakePiToolApplication__records_and_closes() -> None:
    fake = FakePiToolApplication()
    result = fake.invoke(
        name="projectkoios_workspace",
        tool_call_id="call-1",
        arguments={},
        cancelled=threading.Event(),
    )
    assert result["isError"] is False
    assert fake.invocations == [("projectkoios_workspace", "call-1", {}, False)]
    fake.close()
    assert fake.closed


def test__FakeBridgeProcess__records_blocks_and_fails() -> None:
    fake = FakeBridgeProcess()
    assert fake.request("method", {}, timeout_seconds=1.0) == {"accepted": True}
    fake.notify("event", {"value": 1})
    assert fake.requests == [("method", {})]
    assert fake.notifications == [("event", {"value": 1})]
    fake.failure = BridgeError("injected")
    with pytest.raises(BridgeError, match="injected"):
        fake.request("failed", {}, timeout_seconds=1.0)
    fake.close()
    assert fake.closed


@pytest.mark.anyio
async def test__FakeControlConsolePeer__provides_lifecycle_and_streams() -> (
    None
):
    fake = FakeControlConsolePeer()
    await fake.start()
    assert fake.started
    assert cast(str, (await fake.pi_create())["schema"]).endswith(":1")
    assert fake.create_count == 1

    async def connected() -> bool:
        return False

    events = [
        event async for event in fake.pi_prompt_stream("hello", connected)
    ]
    assert [event["event"] for event in events] == ["text", "settled"]
    await fake.close()
    assert fake.closed


def test__FakeApplications__provide_deterministic_boundaries() -> None:
    collaboration = FakeCollaborationApplication()
    assert cast(str, collaboration.snapshot()["schema"]).endswith(":2")

    tasks = FakeTaskManagementApplication()
    assert tasks.task("known")["task"] == {"id": "known"}
    with pytest.raises(TaskNotFoundError):
        tasks.task("missing")
    tasks.edit_task(task_id="known", source_digest="a" * 64, task={})
    assert tasks.edits == 1
    tasks.fail_project = True
    with pytest.raises(TaskValidationError):
        tasks.project()


def test__FakeEvidenceSources__provide_success_and_failure_modes() -> None:
    session = PublicIntercomSession(
        session_id="session-1",
        name="projectkoios-bootstrap:task",
        model="fixture/model",
        cwd="/tmp/repository",
        status="idle",
    )
    assert FakeIntercomRosterSource((session,)).sessions() == (session,)
    with pytest.raises(CollaborationError, match="unavailable"):
        FakeIntercomRosterSource(unavailable=True).sessions()

    git = FakeGitClient()
    assert git.run(None, "rev-parse", "HEAD").stdout == b"a" * 40 + b"\n"
    with pytest.raises(GitCommandError, match="injected"):
        FakeGitClient(fail=True).run(None, "rev-parse", "HEAD")
