from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from projectkoios.bootstrap.console import server as server_module
from projectkoios.bootstrap.console.server import (
    ControlConsoleServerError,
    create_managed_app,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)


def _arguments(workspace: dict[str, object]) -> list[str]:
    return [
        "--config",
        str(_CONFIG_PATH),
        "--validated-workspace",
        json.dumps(workspace, sort_keys=True, separators=(",", ":")),
        "--runtime-token",
        "managed-token",
    ]


def test__ControlConsoleServer__rejects_changed_workspace() -> None:
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    changed = workspace.validated_mapping()
    changed["repositoryRoot"] = "/Users/example/other"

    with pytest.raises(
        ControlConsoleServerError,
        match="does not match configuration",
    ):
        create_managed_app(_arguments(changed))


def test__ControlConsoleServer__composes_fastapi_and_peer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    captured: dict[str, Any] = {}
    expected_app = FastAPI()

    def fake_app(**keywords: Any) -> FastAPI:
        captured.update(keywords)
        return expected_app

    monkeypatch.setattr(
        server_module.shutil, "which", lambda _name: sys.executable
    )
    monkeypatch.setattr(server_module, "_PEER_MODULE", Path("AGENTS.md"))
    monkeypatch.setattr(server_module, "create_control_console_app", fake_app)

    app, configuration = create_managed_app(
        _arguments(workspace.validated_mapping())
    )

    assert app is expected_app
    assert configuration.server.host == "127.0.0.1"
    assert captured["workspace"] == workspace
    assert captured["configuration"] == configuration
    assert (
        captured["tasks"].__class__.__name__
        == "PythonTaskManagementApplication"
    )
    assert captured["peer"].__class__.__name__ == "TypeScriptControlConsolePeer"
    asyncio.run(captured["peer"].close())
