"""Run the deterministic real-FastAPI browser-audit server."""

from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import tempfile
from collections.abc import AsyncIterator
from pathlib import Path
from typing import cast

import uvicorn
from projectkoios.bootstrap.console.app import create_control_console_app
from projectkoios.bootstrap.console.collaboration import (
    PythonCollaborationApplication,
)
from projectkoios.bootstrap.console.config import ControlConsoleConfiguration
from projectkoios.bootstrap.console.peer import (
    ControlConsolePeer,
    ControlConsolePeerError,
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
_AGENT_EDIT_PATH = "README.md"
_AGENT_OLD_TEXT = "# Project Koios Bootstrap\n"
_AGENT_NEW_TEXT = "# Project Koios Bootstrap (browser audit)\n"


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
        if text == "Run repository mutation audit":
            assistant_text = await self._repository_mutation_evidence()
        else:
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

    async def _repository_mutation_evidence(self) -> str:
        read = _tool_data(
            await self._delegate.invoke_browser_audit_tool(
                name="projectkoios_read_file",
                tool_call_id="browser-audit-read",
                arguments={"path": _AGENT_EDIT_PATH},
            )
        )
        digest = read.get("sha256")
        if not isinstance(digest, str):
            raise RuntimeError("Repository read evidence lacks a digest")
        await self._delegate.invoke_browser_audit_tool(
            name="projectkoios_edit_file",
            tool_call_id="browser-audit-edit",
            arguments={
                "path": _AGENT_EDIT_PATH,
                "expectedSha256": digest,
                "oldText": _AGENT_OLD_TEXT,
                "newText": _AGENT_NEW_TEXT,
            },
        )
        status = _tool_data(
            await self._delegate.invoke_browser_audit_tool(
                name="projectkoios_git_status",
                tool_call_id="browser-audit-status",
                arguments={},
            )
        )
        diff = _tool_data(
            await self._delegate.invoke_browser_audit_tool(
                name="projectkoios_git_diff",
                tool_call_id="browser-audit-diff",
                arguments={"paths": [_AGENT_EDIT_PATH]},
            )
        )
        entries = status.get("entries")
        diff_text = diff.get("diff")
        if (
            not isinstance(entries, list)
            or not any(
                isinstance(entry, dict)
                and entry.get("path") == _AGENT_EDIT_PATH
                for entry in entries
            )
            or not isinstance(diff_text, str)
            or f"+{_AGENT_NEW_TEXT}" not in diff_text
        ):
            raise RuntimeError("Repository mutation evidence is incomplete")
        try:
            await self._delegate.invoke_browser_audit_tool(
                name="projectkoios_write_file",
                tool_call_id="browser-audit-hostile-path",
                arguments={"path": "../escaped.txt", "content": "escape\n"},
            )
        except ControlConsolePeerError:
            hostile_path = "Hostile path rejected."
        else:
            raise RuntimeError("Repository mutation escaped the workspace")
        return "\n".join(
            [
                "Repository mutation audit passed.",
                f"Git status contains {_AGENT_EDIT_PATH}.",
                "Git diff contains the exact deterministic content.",
                hostile_path,
                "No provider call.",
            ]
        )


def _tool_data(result: JsonObject) -> JsonObject:
    details = result.get("details")
    if not isinstance(details, dict):
        raise RuntimeError("Repository tool result lacks details")
    data = details.get("data")
    if not isinstance(data, dict):
        raise RuntimeError("Repository tool result lacks data")
    return cast(JsonObject, data)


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
    with tempfile.TemporaryDirectory(
        prefix="projectkoios-bootstrap-browser-audit-"
    ) as temporary_directory:
        fixture_root = Path(temporary_directory) / "repository"
        _create_disposable_repository(fixture_root)
        config_path = fixture_root / _CONFIG_PATH.relative_to(_REPOSITORY_ROOT)
        workspace = RepositoryWorkspaceConfiguration.load(
            config_path=config_path
        )
        configuration = ControlConsoleConfiguration.load(
            source_path=config_path,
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
            environment={
                **os.environ,
                "PROJECTKOIOS_CONTROL_CONSOLE_BROWSER_AUDIT": "1",
            },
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


def _create_disposable_repository(destination: Path) -> None:
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("git is unavailable")
    subprocess.run(
        [
            git,
            "clone",
            "--quiet",
            "--no-hardlinks",
            str(_REPOSITORY_ROOT),
            str(destination),
        ],
        check=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    source_build = _REPOSITORY_ROOT / "typescript/apps/control/console/dist/web"
    fixture_build = destination / "typescript/apps/control/console/dist/web"
    if not source_build.is_dir():
        raise RuntimeError("built browser assets are unavailable")
    fixture_build.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_build, fixture_build)
    source_head = subprocess.run(
        [git, "-C", str(_REPOSITORY_ROOT), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    fixture_head = subprocess.run(
        [git, "-C", str(destination), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if source_head != fixture_head:
        raise RuntimeError(
            "disposable browser-audit repository does not match source HEAD"
        )


if __name__ == "__main__":
    main()
