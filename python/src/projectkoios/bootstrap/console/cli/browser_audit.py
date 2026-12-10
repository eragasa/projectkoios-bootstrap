"""Run the deterministic real-FastAPI browser-audit server."""

from __future__ import annotations

import asyncio
import os
import shutil
from collections.abc import AsyncIterator
from pathlib import Path

import uvicorn
from projectkoios.bootstrap.console.app import create_control_console_app
from projectkoios.bootstrap.console.collaboration import (
    PythonCollaborationApplication,
)
from projectkoios.bootstrap.console.config import ControlConsoleConfiguration
from projectkoios.bootstrap.console.peer import (
    ControlConsolePeer,
    DisconnectProbe,
    JsonObject,
    TypeScriptControlConsolePeer,
)
from projectkoios.bootstrap.console.repository_tools import (
    RepositoryPiToolApplication,
)
from projectkoios.bootstrap.console.task_management import (
    PythonTaskManagementApplication,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)
_PEER_MODULE = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/dist/server/server/pi-peer.js"
)
_TIMESTAMP = "2026-01-01T00:00:00.000Z"


class BrowserAuditPeer(ControlConsolePeer):
    """Cover child lifecycle with deterministic provider replacements."""

    def __init__(self, delegate: TypeScriptControlConsolePeer) -> None:
        self._delegate = delegate
        self._active: JsonObject | None = None
        self._abort: asyncio.Event | None = None

    async def start(self) -> None:
        await self._delegate.start()

    async def close(self) -> None:
        if self._abort is not None:
            self._abort.set()
        await self._delegate.close()

    async def pi_snapshot(self) -> JsonObject:
        return {
            "schema": "projectkoios.control.pi-browser-session:1",
            "limits": {
                "maxPromptCharacters": 20_000,
                "maxTranscriptEntries": 500,
            },
            "active": self._active,
            "available": [
                {
                    "id": "e2e-persisted-session",
                    "name": "Project Koios control console",
                    "created": _TIMESTAMP,
                    "modified": _TIMESTAMP,
                    "messageCount": 1,
                    "firstMessage": "Persisted E2E session",
                }
            ],
        }

    async def pi_list(self) -> JsonObject:
        snapshot = await self.pi_snapshot()
        return {
            "schema": "projectkoios.control.pi-browser-session-list:1",
            "available": snapshot["available"],
        }

    async def pi_create(self) -> JsonObject:
        self._active = _active_session("e2e-active-session")
        return await self.pi_snapshot()

    async def pi_resume(self, session_id: str) -> JsonObject:
        self._active = _active_session(session_id)
        return await self.pi_snapshot()

    async def pi_abort(self) -> JsonObject:
        if self._active is not None:
            self._active = {**self._active, "busy": False}
        if self._abort is not None:
            self._abort.set()
        return await self.pi_snapshot()

    def openui_stream(
        self,
        task: JsonObject,
        disconnected: DisconnectProbe,
    ) -> AsyncIterator[JsonObject]:
        del task, disconnected
        return _openui_events()

    def pi_prompt_stream(
        self,
        text: str,
        disconnected: DisconnectProbe,
    ) -> AsyncIterator[JsonObject]:
        del disconnected
        return self._prompt_events(text)

    async def _prompt_events(self, text: str) -> AsyncIterator[JsonObject]:
        if self._active is None:
            raise RuntimeError("No active E2E session")
        existing_transcript = self._active.get("transcript")
        transcript = (
            list(existing_transcript)
            if isinstance(existing_transcript, list)
            else []
        )
        user = {
            "id": "e2e-user-entry",
            "role": "user",
            "timestamp": _TIMESTAMP,
            "content": [{"type": "text", "text": text}],
        }
        transcript.append(user)
        self._active = {**self._active, "busy": True, "transcript": transcript}
        yield {"event": "session", "data": self._active}
        yield {"event": "transcript", "data": {"entry": user}}
        if text == "Wait for abort":
            aborted = asyncio.Event()
            self._abort = aborted
            await aborted.wait()
            self._abort = None
            yield {"event": "settled", "data": {"aborted": True}}
            return
        assistant_text = "\n".join(
            [
                "Browser audit response.",
                "```openui",
                (
                    'root = TaskDashboard("Browser audit", '
                    '"Contained response", [metric], [panel])'
                ),
                'metric = Metric("Result", "Passed")',
                (
                    'panel = TaskPanel("Evidence", "Deterministic E2E", '
                    '["No provider call"])'
                ),
                "```",
            ]
        )
        assistant = {
            "id": "e2e-assistant-entry",
            "role": "assistant",
            "timestamp": _TIMESTAMP,
            "content": [{"type": "text", "text": assistant_text}],
        }
        yield {"event": "text", "data": {"delta": "Browser audit response."}}
        transcript.append(assistant)
        self._active = {**self._active, "busy": False, "transcript": transcript}
        yield {"event": "transcript", "data": {"entry": assistant}}
        yield {"event": "settled", "data": {"aborted": False}}


def _active_session(session_id: str) -> JsonObject:
    return {
        "id": session_id,
        "name": "E2E browser session",
        "provider": "e2e",
        "model": "deterministic",
        "thinkingLevel": "off",
        "busy": False,
        "transcript": [],
    }


async def _openui_events() -> AsyncIterator[JsonObject]:
    yield {
        "event": "ready",
        "data": {"provider": "e2e", "model": "deterministic"},
    }
    yield {
        "event": "message",
        "data": {
            "text": "\n".join(
                [
                    (
                        'root = TaskDashboard("Browser audit", '
                        '"Read-only preview", [metric], [panel])'
                    ),
                    'metric = Metric("Result", "Passed")',
                    (
                        'panel = TaskPanel("Evidence", "Deterministic E2E", '
                        '["No provider call"])'
                    ),
                ]
            )
        },
    }
    yield {"event": "settled", "data": {"aborted": False}}


def main() -> None:
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    configuration = ControlConsoleConfiguration.load(
        source_path=_CONFIG_PATH,
        workspace=workspace,
    )
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node is unavailable")
    tools = RepositoryPiToolApplication(
        workspace=workspace,
        configuration=configuration.repository_tools,
    )
    delegate = TypeScriptControlConsolePeer(
        node=Path(node),
        module=_PEER_MODULE,
        workspace=workspace,
        configuration=configuration,
        tools=tools,
        environment=os.environ,
    )
    tasks = PythonTaskManagementApplication(
        workspace=workspace,
        max_document_bytes=configuration.tasks.max_document_bytes,
        max_documents=configuration.tasks.max_documents,
        max_diff_bytes=configuration.tasks.max_diff_bytes,
    )
    collaboration = PythonCollaborationApplication(
        workspace=workspace,
        environment=os.environ,
    )
    app = create_control_console_app(
        workspace=workspace,
        configuration=configuration,
        tasks=tasks,
        collaboration=collaboration,
        peer=BrowserAuditPeer(delegate),
    )
    uvicorn.run(
        app,
        host=configuration.server.host,
        port=configuration.server.port,
        access_log=True,
        proxy_headers=False,
        server_header=False,
    )


if __name__ == "__main__":
    main()
