"""Lifecycle-bound Python adapter for the TypeScript Pi SDK peer."""

from __future__ import annotations

import asyncio
import json
import threading
import time
import uuid
from abc import ABC, abstractmethod
from collections.abc import (
    AsyncGenerator,
    AsyncIterator,
    Awaitable,
    Callable,
    Mapping,
)
from contextlib import aclosing
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from projectkoios.bootstrap.bridge.stdio import (
    BridgeCommand,
    BridgeError,
    BridgeProcess,
)
from projectkoios.bootstrap.console.config import ControlConsoleConfiguration
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext

DisconnectProbe = Callable[[], Awaitable[bool]]
JsonObject = dict[str, object]


class ControlConsolePeerError(RuntimeError):
    """Report a bounded managed-peer lifecycle or operation failure."""


class ControlConsolePeer(ABC):
    """Define the explicit application operations delegated to Pi's SDK peer."""

    @abstractmethod
    async def start(self) -> None:
        """Start and initialize the lifecycle-bound child."""

    @abstractmethod
    async def close(self) -> None:
        """Dispose the child and all active Pi handles."""

    @abstractmethod
    async def project(self) -> JsonObject:
        """Return the current read-only task project projection."""

    @abstractmethod
    async def task(self, task_id: str) -> JsonObject:
        """Return one current read-only task projection."""

    @abstractmethod
    async def collaboration(self) -> JsonObject:
        """Return current bounded collaboration evidence."""

    @abstractmethod
    async def pi_snapshot(self) -> JsonObject:
        """Return available and active Pi browser sessions."""

    @abstractmethod
    async def pi_create(self) -> JsonObject:
        """Create one Pi browser session."""

    @abstractmethod
    async def pi_resume(self, session_id: str) -> JsonObject:
        """Resume one opaque Pi browser session identifier."""

    @abstractmethod
    async def pi_abort(self) -> JsonObject:
        """Abort the active Pi browser session operation."""

    @abstractmethod
    def openui_stream(
        self,
        task: JsonObject,
        disconnected: DisconnectProbe,
    ) -> AsyncIterator[JsonObject]:
        """Stream bounded OpenUI events for one task projection."""

    @abstractmethod
    def pi_prompt_stream(
        self,
        text: str,
        disconnected: DisconnectProbe,
    ) -> AsyncIterator[JsonObject]:
        """Stream bounded active-session events for one prompt."""


@dataclass(frozen=True, slots=True)
class _StreamMessage:
    kind: str
    value: object | None


@dataclass(slots=True)
class _StreamChannel:
    loop: asyncio.AbstractEventLoop
    queue: asyncio.Queue[_StreamMessage]


class TypeScriptControlConsolePeer(ControlConsolePeer):
    """Own one framed TypeScript child for Pi and transitional projections."""

    def __init__(
        self,
        *,
        node: Path,
        module: Path,
        workspace: RepositoryWorkspaceContext,
        configuration: ControlConsoleConfiguration,
        environment: Mapping[str, str],
    ) -> None:
        self._node = node.resolve(strict=True)
        self._module = module.resolve(strict=True)
        self._workspace = workspace
        self._configuration = configuration
        self._environment = dict(environment)
        self._bridge: BridgeProcess | None = None
        self._request_lock = asyncio.Lock()
        self._channels: dict[str, _StreamChannel] = {}
        self._channels_lock = threading.Lock()

    async def start(self) -> None:
        """Spawn the child and negotiate only the reviewed methods."""
        if self._bridge is not None:
            raise ControlConsolePeerError("Pi peer is already started")

        def launch() -> BridgeProcess:
            bridge = BridgeProcess(
                BridgeCommand((str(self._node), str(self._module))),
                environment=self._environment,
                handlers={"console.event": self._handle_event},
                closed_handler=self._handle_bridge_closed,
            )
            try:
                bridge.initialize(
                    local_capabilities=("console.event",),
                    required_capabilities=(
                        "console.initialize",
                        "project.get",
                        "task.get",
                        "collaboration.get",
                        "openui.start",
                        "pi.snapshot",
                        "pi.create",
                        "pi.resume",
                        "pi.abort",
                        "pi.prompt.start",
                        "console.cancel",
                    ),
                )
                result = bridge.request(
                    "console.initialize",
                    {
                        "configPath": str(self._configuration.source_path),
                        "workspace": self._workspace.validated_mapping(),
                        "limits": self._configuration.peer.to_mapping(),
                    },
                    timeout_seconds=self._configuration.server.request_timeout_seconds,
                )
                if (
                    not isinstance(result, dict)
                    or result.get("ready") is not True
                ):
                    raise BridgeError(
                        "Pi peer initialization response is invalid"
                    )
            except BaseException:
                bridge.close()
                raise
            return bridge

        try:
            self._bridge = await asyncio.to_thread(launch)
        except (BridgeError, OSError, ValueError) as error:
            raise ControlConsolePeerError(
                "Pi peer failed to initialize"
            ) from error

    async def close(self) -> None:
        """Cancel stream consumers and stop the exact child process."""
        bridge, self._bridge = self._bridge, None
        with self._channels_lock:
            channels = tuple(self._channels.values())
            self._channels.clear()
        for channel in channels:
            channel.loop.call_soon_threadsafe(
                channel.queue.put_nowait,
                _StreamMessage("error", "Pi peer stopped"),
            )
        if bridge is not None:
            await asyncio.to_thread(bridge.close)

    async def project(self) -> JsonObject:
        return await self._object_request("project.get", {})

    async def task(self, task_id: str) -> JsonObject:
        return await self._object_request("task.get", {"taskId": task_id})

    async def collaboration(self) -> JsonObject:
        return await self._object_request("collaboration.get", {})

    async def pi_snapshot(self) -> JsonObject:
        return await self._object_request("pi.snapshot", {})

    async def pi_create(self) -> JsonObject:
        return await self._object_request("pi.create", {})

    async def pi_resume(self, session_id: str) -> JsonObject:
        return await self._object_request(
            "pi.resume", {"sessionId": session_id}
        )

    async def pi_abort(self) -> JsonObject:
        return await self._object_request("pi.abort", {})

    async def _object_request(self, method: str, params: object) -> JsonObject:
        result = await self._request(method, params)
        if not isinstance(result, dict):
            raise ControlConsolePeerError("Pi peer returned an invalid object")
        return cast(JsonObject, result)

    async def _request(self, method: str, params: object) -> object:
        bridge = self._bridge
        if bridge is None:
            raise ControlConsolePeerError("Pi peer is unavailable")
        async with self._request_lock:
            try:
                return await asyncio.to_thread(
                    bridge.request,
                    method,
                    params,
                    timeout_seconds=(
                        self._configuration.server.request_timeout_seconds
                    ),
                )
            except BridgeError as error:
                raise _public_peer_error(error) from error
            except (BrokenPipeError, OSError) as error:
                raise ControlConsolePeerError(
                    "Pi peer operation failed"
                ) from error

    async def _notify(self, method: str, params: object) -> None:
        bridge = self._bridge
        if bridge is None:
            return
        try:
            await asyncio.to_thread(bridge.notify, method, params)
        except BridgeError, BrokenPipeError, OSError:
            return

    async def _stream(
        self,
        method: str,
        params: JsonObject,
        disconnected: DisconnectProbe,
    ) -> AsyncGenerator[JsonObject]:
        operation_id = uuid.uuid4().hex
        queue: asyncio.Queue[_StreamMessage] = asyncio.Queue()
        channel = _StreamChannel(asyncio.get_running_loop(), queue)
        with self._channels_lock:
            self._channels[operation_id] = channel
        request_sent = False
        completed = False
        cancel_sent = False
        try:
            request_sent = True
            response = await self._request(
                method, {**params, "operationId": operation_id}
            )
            if (
                not isinstance(response, dict)
                or response.get("accepted") is not True
            ):
                raise ControlConsolePeerError("Pi peer rejected a stream")
            deadline = (
                time.monotonic()
                + self._configuration.server.stream_timeout_seconds
            )
            while True:
                if time.monotonic() >= deadline:
                    await self._notify(
                        "console.cancel", {"operationId": operation_id}
                    )
                    cancel_sent = True
                    raise ControlConsolePeerError("Pi peer stream timed out")
                if await disconnected():
                    await self._notify(
                        "console.cancel", {"operationId": operation_id}
                    )
                    cancel_sent = True
                    return
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=0.1)
                except TimeoutError:
                    continue
                if message.kind == "event":
                    if not isinstance(message.value, dict):
                        raise ControlConsolePeerError(
                            "Pi peer stream event is invalid"
                        )
                    yield cast(JsonObject, message.value)
                elif message.kind == "complete":
                    completed = True
                    return
                else:
                    detail = (
                        message.value[:2_000]
                        if isinstance(message.value, str)
                        else "remote stream failure"
                    )
                    raise ControlConsolePeerError(
                        f"Pi peer stream failed: {detail}"
                    )
        finally:
            if request_sent and not completed and not cancel_sent:
                await self._notify(
                    "console.cancel", {"operationId": operation_id}
                )
            with self._channels_lock:
                self._channels.pop(operation_id, None)

    async def _openui_stream(
        self,
        task: JsonObject,
        disconnected: DisconnectProbe,
    ) -> AsyncGenerator[JsonObject]:
        async with aclosing(
            self._stream("openui.start", {"task": task}, disconnected)
        ) as events:
            async for event in events:
                yield event

    def openui_stream(
        self,
        task: JsonObject,
        disconnected: DisconnectProbe,
    ) -> AsyncGenerator[JsonObject]:
        return self._openui_stream(task, disconnected)

    async def _pi_prompt_stream(
        self,
        text: str,
        disconnected: DisconnectProbe,
    ) -> AsyncGenerator[JsonObject]:
        async with aclosing(
            self._stream("pi.prompt.start", {"text": text}, disconnected)
        ) as events:
            async for event in events:
                yield event

    def pi_prompt_stream(
        self,
        text: str,
        disconnected: DisconnectProbe,
    ) -> AsyncGenerator[JsonObject]:
        return self._pi_prompt_stream(text, disconnected)

    def _handle_bridge_closed(self, error: BridgeError) -> None:
        detail = str(error)[:2_000]
        with self._channels_lock:
            channels = tuple(self._channels.values())
        for channel in channels:
            channel.loop.call_soon_threadsafe(
                channel.queue.put_nowait,
                _StreamMessage("error", f"bridge closed: {detail}"),
            )

    def _handle_event(self, params: object) -> None:
        if not isinstance(params, dict):
            raise ControlConsolePeerError("Pi peer notification is invalid")
        operation_id = params.get("operationId")
        kind = params.get("kind")
        if type(operation_id) is not str or kind not in {
            "event",
            "complete",
            "error",
        }:
            raise ControlConsolePeerError("Pi peer notification is invalid")
        with self._channels_lock:
            channel = self._channels.get(operation_id)
        if channel is None:
            return
        value = (
            params.get("event") if kind == "event" else params.get("message")
        )
        channel.loop.call_soon_threadsafe(
            channel.queue.put_nowait,
            _StreamMessage(cast(str, kind), value),
        )


def _public_peer_error(error: BridgeError) -> ControlConsolePeerError:
    message = str(error)
    if message in {
        "task does not exist",
        "Pi session does not exist",
        "No active Pi session",
    }:
        return ControlConsolePeerError(f"not-found:{message}")
    if message == "Pi session is busy":
        return ControlConsolePeerError(f"conflict:{message}")
    if message in {
        "Pi session id is required",
        "Prompt must not be empty",
        "Prompt exceeds the configured limit",
    }:
        return ControlConsolePeerError(f"invalid:{message}")
    return ControlConsolePeerError("Pi peer operation failed")


def canonical_workspace_json(workspace: RepositoryWorkspaceContext) -> str:
    """Serialize the exact private workspace scope deterministically."""
    return json.dumps(
        workspace.validated_mapping(),
        sort_keys=True,
        separators=(",", ":"),
    )


__all__ = [
    "ControlConsolePeer",
    "ControlConsolePeerError",
    "DisconnectProbe",
    "JsonObject",
    "TypeScriptControlConsolePeer",
    "canonical_workspace_json",
]
