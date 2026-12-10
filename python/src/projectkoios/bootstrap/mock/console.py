"""Deterministic tested doubles for Bootstrap console boundaries."""

from __future__ import annotations

import subprocess
import threading
from collections.abc import AsyncIterator

from projectkoios.bootstrap.bridge.stdio import BridgeError
from projectkoios.bootstrap.console.collaboration import (
    CollaborationApplication,
    CollaborationError,
    IntercomRosterSource,
    PublicIntercomSession,
)
from projectkoios.bootstrap.console.config import (
    SUPPORTED_REPOSITORY_TOOL_NAMES,
)
from projectkoios.bootstrap.console.peer import (
    ControlConsolePeer,
    ControlConsolePeerError,
    DisconnectProbe,
    JsonObject,
)
from projectkoios.bootstrap.console.repository_tools import PiToolApplication
from projectkoios.bootstrap.console.task_management import (
    TaskManagementApplication,
    TaskNotFoundError,
    TaskValidationError,
)
from projectkoios.bootstrap.integrations.git.client import GitCommandError


class FakePiToolApplication(PiToolApplication):
    """Record bounded Pi callback invocations without repository effects."""

    def __init__(self) -> None:
        self.invocations: list[tuple[str, str, JsonObject, bool]] = []
        self.closed = False

    def tool_names(self) -> tuple[str, ...]:
        return SUPPORTED_REPOSITORY_TOOL_NAMES

    def invoke(
        self,
        *,
        name: str,
        tool_call_id: str,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        self.invocations.append(
            (name, tool_call_id, arguments, cancelled.is_set())
        )
        return {
            "content": [{"type": "text", "text": "workspace"}],
            "isError": False,
        }

    def close(self) -> None:
        self.closed = True


class FakeBridgeProcess:
    """Record peer requests and notifications with controllable failures."""

    def __init__(self) -> None:
        self.requests: list[tuple[str, object]] = []
        self.notifications: list[tuple[str, object]] = []
        self.closed = False
        self.failure: BridgeError | None = None
        self.block_requests = False
        self.request_entered = threading.Event()
        self.request_release = threading.Event()

    def request(
        self,
        method: str,
        params: object,
        *,
        timeout_seconds: float,
    ) -> object:
        del timeout_seconds
        if self.failure is not None:
            raise self.failure
        self.requests.append((method, params))
        self.request_entered.set()
        if self.block_requests:
            self.request_release.wait(timeout=2.0)
        return {"accepted": True}

    def notify(self, method: str, params: object) -> None:
        self.notifications.append((method, params))

    def close(self) -> None:
        self.closed = True


class FakeControlConsolePeer(ControlConsolePeer):
    """Provide deterministic session and stream behavior for FastAPI tests."""

    def __init__(self) -> None:
        self.started = False
        self.closed = False
        self.create_count = 0
        self.fail_stream = False

    async def start(self) -> None:
        self.started = True

    async def close(self) -> None:
        self.closed = True

    async def pi_snapshot(self) -> JsonObject:
        return {"schema": "projectkoios.control.pi-browser-session:1"}

    async def pi_list(self) -> JsonObject:
        return {
            "schema": "projectkoios.control.pi-browser-session-list:1",
            "available": [],
        }

    async def pi_create(self) -> JsonObject:
        self.create_count += 1
        return await self.pi_snapshot()

    async def pi_resume(self, session_id: str) -> JsonObject:
        return {
            "schema": "projectkoios.control.pi-browser-session:1",
            "sessionId": session_id,
        }

    async def pi_abort(self) -> JsonObject:
        return await self.pi_snapshot()

    async def _events(self, event: str) -> AsyncIterator[JsonObject]:
        if self.fail_stream:
            raise ControlConsolePeerError("/Users/example/private/stream/path")
        yield {"event": event, "data": {"value": "bounded"}}
        yield {"event": "settled", "data": {"aborted": False}}

    def openui_stream(
        self,
        task: JsonObject,
        disconnected: DisconnectProbe,
    ) -> AsyncIterator[JsonObject]:
        del task, disconnected
        return self._events("ready")

    def pi_prompt_stream(
        self,
        text: str,
        disconnected: DisconnectProbe,
    ) -> AsyncIterator[JsonObject]:
        del text, disconnected
        return self._events("text")


class FakeCollaborationApplication(CollaborationApplication):
    """Return one deterministic path-free collaboration snapshot."""

    def snapshot(self) -> JsonObject:
        return {"schema": "projectkoios.control.collaboration:2"}


class FakeTaskManagementApplication(TaskManagementApplication):
    """Provide deterministic task reads, edits, and injected failures."""

    def __init__(self) -> None:
        self.fail_project = False
        self.edits = 0

    def project(self) -> JsonObject:
        if self.fail_project:
            raise TaskValidationError("/Users/example/private/repository/path")
        return {"schema": "projectkoios.control.task-project:2"}

    def task(self, task_id: str) -> JsonObject:
        if task_id == "missing":
            raise TaskNotFoundError("task does not exist")
        return {
            "schema": "projectkoios.control.task:2",
            "task": {"id": task_id},
        }

    def editable_task(self, task_id: str) -> JsonObject:
        if task_id == "missing":
            raise TaskNotFoundError("task does not exist")
        return {
            "schema": "projectkoios.control.task-edit:1",
            "taskId": task_id,
            "sourceDigest": "a" * 64,
            "task": {"title": "Editable"},
        }

    def edit_task(
        self, *, task_id: str, source_digest: str, task: JsonObject
    ) -> JsonObject:
        self.edits += 1
        return {
            "schema": "projectkoios.control.task-edit-result:1",
            "changed": True,
            "sourceDigest": source_digest,
            "task": {"task": {"id": task_id, **task}},
            "git": {"schema": "projectkoios.control.task-git-review:1"},
        }


class FakeIntercomRosterSource(IntercomRosterSource):
    """Return configured public sessions or one injected failure."""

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


class FakeGitClient:
    """Return deterministic collaboration Git evidence or fail."""

    def __init__(self, *, fail: bool = False) -> None:
        self._fail = fail

    def run(
        self, _repository: object, *arguments: str, **_kwargs: object
    ) -> subprocess.CompletedProcess[bytes]:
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


__all__ = [
    "FakeBridgeProcess",
    "FakeCollaborationApplication",
    "FakeControlConsolePeer",
    "FakeGitClient",
    "FakeIntercomRosterSource",
    "FakePiToolApplication",
    "FakeTaskManagementApplication",
]
