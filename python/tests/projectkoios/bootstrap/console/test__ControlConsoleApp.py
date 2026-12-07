from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from projectkoios.bootstrap.console.app import (
    BoundedApiMiddleware,
    create_control_console_app,
)
from projectkoios.bootstrap.console.config import (
    ControlConsoleConfiguration,
    ControlConsolePeerConfiguration,
    ControlConsoleServerConfiguration,
    ControlConsoleWebConfiguration,
)
from projectkoios.bootstrap.console.peer import (
    ControlConsolePeer,
    ControlConsolePeerError,
    DisconnectProbe,
    JsonObject,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)


class FakePeer(ControlConsolePeer):
    def __init__(self) -> None:
        self.started = False
        self.closed = False
        self.create_count = 0
        self.fail_project = False
        self.fail_stream = False

    async def start(self) -> None:
        self.started = True

    async def close(self) -> None:
        self.closed = True

    async def project(self) -> JsonObject:
        if self.fail_project:
            raise ControlConsolePeerError(
                "/Users/example/private/repository/path"
            )
        return {"schema": "projectkoios.control.task-project:2"}

    async def task(self, task_id: str) -> JsonObject:
        if task_id == "missing":
            raise ControlConsolePeerError("not-found:task does not exist")
        return {
            "schema": "projectkoios.control.task:2",
            "task": {"id": task_id},
        }

    async def collaboration(self) -> JsonObject:
        return {"schema": "projectkoios.control.collaboration:2"}

    async def pi_snapshot(self) -> JsonObject:
        return {"schema": "projectkoios.control.pi-browser-session:1"}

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


def _configuration(tmp_path: Path, *, max_request_bytes: int = 65_536):
    web = tmp_path / "web"
    web.mkdir()
    (web / "index.html").write_text("<!doctype html><title>FastAPI</title>")
    return ControlConsoleConfiguration(
        source_path=_CONFIG_PATH,
        server=ControlConsoleServerConfiguration(
            host="127.0.0.1",
            port=4320,
            max_request_bytes=max_request_bytes,
            request_timeout_seconds=5.0,
            stream_timeout_seconds=5.0,
        ),
        web=ControlConsoleWebConfiguration(
            development_port=5174,
            build_directory=web,
        ),
        peer=ControlConsolePeerConfiguration(
            max_document_bytes=262_144,
            max_documents=512,
            max_openui_response_characters=100_000,
            max_openui_retries=1,
            max_prompt_characters=20_000,
            max_event_characters=100_000,
            max_transcript_entries=500,
            max_sessions=100,
        ),
    )


def _app(tmp_path: Path, peer: FakePeer, *, max_request_bytes: int = 65_536):
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    return create_control_console_app(
        workspace=workspace,
        configuration=_configuration(
            tmp_path, max_request_bytes=max_request_bytes
        ),
        peer=peer,
    )


def test__ControlConsoleApp__serves_api_static_and_sse(tmp_path: Path) -> None:
    peer = FakePeer()
    with TestClient(_app(tmp_path, peer)) as client:
        assert peer.started
        assert client.get("/api/project").json()["schema"].endswith(":2")
        assert client.get("/api/collaboration").status_code == 200
        assert client.get("/api/pi/session").status_code == 200
        static = client.get("/")
        assert static.text.endswith("</title>")
        assert static.headers["access-control-allow-origin"] == "*"
        assert static.headers["x-content-type-options"] == "nosniff"
        task_stream = client.get("/api/task/openui?task=known")
        assert task_stream.status_code == 200
        assert "event: ready" in task_stream.text
        prompt_stream = client.post(
            "/api/pi/session/prompt", json={"text": "hello"}
        )
        assert "event: text" in prompt_stream.text
    assert peer.closed


def test__ControlConsoleApp__rejects_origin_and_body_before_mutation(
    tmp_path: Path,
) -> None:
    peer = FakePeer()
    with TestClient(_app(tmp_path, peer, max_request_bytes=32)) as client:
        rejected = client.post(
            "/api/pi/session",
            headers={"Origin": "https://example.invalid"},
            json={"action": "create"},
        )
        assert rejected.status_code == 403
        oversized = client.post(
            "/api/pi/session",
            content=b"{" + b'"padding":"' + b"x" * 64 + b'"}',
            headers={"Content-Type": "application/json"},
        )
        assert oversized.status_code == 413
    assert peer.create_count == 0


def test__ControlConsoleApp__validates_exact_mutation_fields(
    tmp_path: Path,
) -> None:
    peer = FakePeer()
    with TestClient(_app(tmp_path, peer)) as client:
        invalid = client.post(
            "/api/pi/session",
            json={"action": "create", "repositoryRoot": "/tmp/escape"},
        )
        assert invalid.status_code == 400
        duplicate = client.post(
            "/api/pi/session",
            content=b'{"action":"create","action":"resume"}',
            headers={"Content-Type": "application/json"},
        )
        assert duplicate.status_code == 400
        assert peer.create_count == 0
        assert client.get("/api/task?task=missing").status_code == 404


@pytest.mark.anyio
async def test__BoundedApiMiddleware__uses_total_body_deadline() -> None:
    called = False
    chunk = 0

    async def application(_scope, _receive, _send) -> None:
        nonlocal called
        called = True

    async def receive():
        nonlocal chunk
        await asyncio.sleep(0.03)
        chunk += 1
        return {
            "type": "http.request",
            "body": b"x",
            "more_body": True,
        }

    messages: list[dict[str, object]] = []

    async def send(message) -> None:
        messages.append(message)

    middleware = BoundedApiMiddleware(
        application,
        allowed_origins=frozenset(),
        max_request_bytes=64,
        request_timeout_seconds=0.05,
    )
    await middleware(
        {
            "type": "http",
            "method": "POST",
            "path": "/api/pi/session",
            "headers": [],
        },
        receive,
        send,
    )

    assert not called
    assert messages[0]["status"] == 408


def test__ControlConsoleApp__hides_internal_failure_paths(
    tmp_path: Path,
) -> None:
    peer = FakePeer()
    with TestClient(_app(tmp_path, peer)) as client:
        peer.fail_project = True
        response = client.get("/api/project")
    assert response.status_code == 500
    assert response.json() == {"error": "Control-console operation failed"}
    assert "/Users/" not in response.text


def test__ControlConsoleApp__hides_internal_stream_failure_paths(
    tmp_path: Path,
) -> None:
    peer = FakePeer()
    with TestClient(_app(tmp_path, peer)) as client:
        peer.fail_stream = True
        response = client.post("/api/pi/session/prompt", json={"text": "hello"})
    assert response.status_code == 200
    assert "Pi session prompt failed" in response.text
    assert "/Users/" not in response.text
