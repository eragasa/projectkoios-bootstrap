"""Managed FastAPI process entrypoint for the control console."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from projectkoios.bootstrap.console.app import create_control_console_app
from projectkoios.bootstrap.console.collaboration import (
    PythonCollaborationApplication,
)
from projectkoios.bootstrap.console.config import (
    ControlConsoleConfiguration,
    ControlConsoleConfigurationError,
)
from projectkoios.bootstrap.console.peer import TypeScriptControlConsolePeer
from projectkoios.bootstrap.console.repository_tools import (
    PiToolError,
    RepositoryPiToolApplication,
)
from projectkoios.bootstrap.console.task_management import (
    PythonTaskManagementApplication,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
    RepositoryWorkspaceError,
)

_PEER_MODULE = Path(
    "typescript/apps/control/console/dist/server/server/pi-peer.js"
)


class ControlConsoleServerError(RuntimeError):
    """Report a bounded managed-server startup failure."""


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="projectkoios-bootstrap-server")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--validated-workspace", required=True)
    parser.add_argument("--runtime-token", required=True)
    return parser


def create_managed_app(
    arguments: Sequence[str] | None = None,
) -> tuple[FastAPI, ControlConsoleConfiguration]:
    """Revalidate managed scope and compose the production FastAPI app."""
    parsed = _parser().parse_args(arguments)
    if not parsed.runtime_token:
        raise ControlConsoleServerError("runtime token is required")
    try:
        expected = json.loads(parsed.validated_workspace)
    except json.JSONDecodeError as error:
        raise ControlConsoleServerError(
            "validated repository workspace is invalid"
        ) from error
    try:
        workspace = RepositoryWorkspaceConfiguration.load(
            config_path=parsed.config,
            environ=os.environ,
        )
        configuration = ControlConsoleConfiguration.load(
            source_path=parsed.config,
            workspace=workspace,
        )
    except (
        OSError,
        RepositoryWorkspaceError,
        ControlConsoleConfigurationError,
        PiToolError,
    ) as error:
        raise ControlConsoleServerError(
            "control-console configuration is invalid"
        ) from error
    if expected != workspace.validated_mapping():
        raise ControlConsoleServerError(
            "validated repository workspace does not match configuration"
        )
    node = shutil.which("node")
    peer_module = workspace.worktree.root / _PEER_MODULE
    if node is None or not peer_module.is_file():
        raise ControlConsoleServerError("TypeScript Pi peer is unavailable")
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
    tools = RepositoryPiToolApplication(
        workspace=workspace,
        configuration=configuration.repository_tools,
    )
    peer = TypeScriptControlConsolePeer(
        node=Path(node),
        module=peer_module,
        workspace=workspace,
        configuration=configuration,
        tools=tools,
        environment=os.environ,
    )
    return create_control_console_app(
        workspace=workspace,
        configuration=configuration,
        tasks=tasks,
        collaboration=collaboration,
        peer=peer,
    ), configuration


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the exact managed FastAPI listener until shutdown."""
    try:
        app, configuration = create_managed_app(arguments)
        uvicorn.run(
            app,
            host=configuration.server.host,
            port=configuration.server.port,
            access_log=True,
            log_level="info",
            proxy_headers=False,
            server_header=False,
            timeout_graceful_shutdown=5,
        )
    except ControlConsoleServerError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
