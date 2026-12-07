"""Python-owned callback effects for TypeScript Pi proxy tools."""

from __future__ import annotations

import json
import threading
from abc import ABC, abstractmethod

from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext

JsonObject = dict[str, object]


class PiToolError(RuntimeError):
    """Report a rejected or failed Pi proxy-tool callback."""


class PiToolApplication(ABC):
    """Define the Python-owned effect boundary for Pi proxy tools."""

    @abstractmethod
    def tool_names(self) -> tuple[str, ...]:
        """Return the exact TypeScript proxy definitions enabled by Python."""

    @abstractmethod
    def invoke(
        self,
        *,
        name: str,
        tool_call_id: str,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        """Execute one bounded callback and return a Pi tool result."""


class WorkspacePiToolApplication(PiToolApplication):
    """Expose one harmless workspace-identity callback through the peer."""

    _WORKSPACE_TOOL = "projectkoios_workspace"

    def __init__(
        self,
        *,
        workspace: RepositoryWorkspaceContext,
        max_result_characters: int,
    ) -> None:
        if max_result_characters <= 0:
            raise ValueError("tool result limit must be positive")
        self._workspace = workspace
        self._max_result_characters = max_result_characters

    def tool_names(self) -> tuple[str, ...]:
        """Enable only the reviewed path-free workspace proxy."""
        return (self._WORKSPACE_TOOL,)

    def invoke(
        self,
        *,
        name: str,
        tool_call_id: str,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        """Return opaque workspace identity without filesystem authority."""
        if cancelled.is_set():
            raise PiToolError("Pi tool callback was cancelled")
        if name != self._WORKSPACE_TOOL:
            raise PiToolError("Pi tool is not enabled")
        if (
            type(tool_call_id) is not str
            or not tool_call_id
            or len(tool_call_id) > 256
        ):
            raise PiToolError("Pi tool call identifier is invalid")
        if type(arguments) is not dict or arguments:
            raise PiToolError("Pi workspace tool accepts no arguments")
        identity = self._workspace.public_mapping()
        text = json.dumps(
            identity,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        )
        if len(text) > self._max_result_characters:
            raise PiToolError("Pi tool result exceeds its configured limit")
        if cancelled.is_set():
            raise PiToolError("Pi tool callback was cancelled")
        return {
            "content": [{"type": "text", "text": text}],
            "details": {
                "schema": "projectkoios.control.pi-tool-result:1",
                "workspace": identity,
            },
            "isError": False,
        }
