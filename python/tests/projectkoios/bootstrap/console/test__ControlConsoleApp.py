from __future__ import annotations

import asyncio
from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from projectkoios.bootstrap.console.app import (
    BoundedApiMiddleware,
    create_control_console_app,
)
from projectkoios.bootstrap.console.config import (
    ControlConsoleConfiguration,
    ControlConsoleWebConfiguration,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)
from projectkoios.bootstrap.mock import (
    FakeCollaborationApplication as FakeCollaboration,
)
from projectkoios.bootstrap.mock import (
    FakeControlConsolePeer as FakePeer,
)
from projectkoios.bootstrap.mock import (
    FakeTaskManagementApplication as FakeTasks,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)


def _configuration(tmp_path: Path, *, max_request_bytes: int = 65_536):
    web = tmp_path / "web"
    web.mkdir()
    (web / "index.html").write_text("<!doctype html><title>FastAPI</title>")
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    configuration = ControlConsoleConfiguration.load(
        source_path=_CONFIG_PATH,
        workspace=workspace,
    )
    return replace(
        configuration,
        server=replace(
            configuration.server,
            max_request_bytes=max_request_bytes,
            request_timeout_seconds=5.0,
            stream_timeout_seconds=5.0,
        ),
        web=ControlConsoleWebConfiguration(
            development_port=5174,
            build_directory=web,
        ),
    )


def _app(
    tmp_path: Path,
    peer: FakePeer,
    *,
    tasks: FakeTasks | None = None,
    max_request_bytes: int = 65_536,
):
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    return create_control_console_app(
        workspace=workspace,
        configuration=_configuration(
            tmp_path, max_request_bytes=max_request_bytes
        ),
        tasks=tasks or FakeTasks(),
        collaboration=FakeCollaboration(),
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


def test__ControlConsoleApp__serves_explicit_task_edit_contract(
    tmp_path: Path,
) -> None:
    peer = FakePeer()
    tasks = FakeTasks()
    with TestClient(_app(tmp_path, peer, tasks=tasks)) as client:
        editable = client.get("/api/task/edit?task=known")
        assert editable.status_code == 200
        payload = editable.json()
        edited = client.post(
            "/api/task/edit",
            json={
                "taskId": payload["taskId"],
                "sourceDigest": payload["sourceDigest"],
                "task": payload["task"],
            },
        )
        assert edited.status_code == 200
        assert edited.json()["schema"] == (
            "projectkoios.control.task-edit-result:1"
        )
        rejected = client.post(
            "/api/task/edit",
            json={
                "taskId": "known",
                "sourceDigest": "a" * 64,
                "task": {},
                "repositoryRoot": "/tmp/escape",
            },
        )
        assert rejected.status_code == 400
    assert tasks.edits == 1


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
    tasks = FakeTasks()
    with TestClient(_app(tmp_path, peer, tasks=tasks)) as client:
        tasks.fail_project = True
        response = client.get("/api/project")
    assert response.status_code == 500
    assert response.json() == {"error": "Task-management operation failed"}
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
