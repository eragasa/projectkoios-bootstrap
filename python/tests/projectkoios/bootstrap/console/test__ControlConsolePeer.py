from __future__ import annotations

import asyncio
import os
import shutil
import sys
import threading
from pathlib import Path
from typing import Any, cast

import pytest
from projectkoios.bootstrap.bridge.stdio import BridgeError
from projectkoios.bootstrap.console.config import ControlConsoleConfiguration
from projectkoios.bootstrap.console.peer import (
    ControlConsolePeerError,
    JsonObject,
    TypeScriptControlConsolePeer,
)
from projectkoios.bootstrap.console.tools import PiToolApplication
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)


class FakeTools(PiToolApplication):
    def __init__(self) -> None:
        self.invocations: list[tuple[str, str, JsonObject, bool]] = []
        self.closed = False

    def tool_names(self) -> tuple[str, ...]:
        return ("projectkoios_workspace",)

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


class FakeBridge:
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


def _peer() -> tuple[TypeScriptControlConsolePeer, FakeBridge]:
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    configuration = ControlConsoleConfiguration.load(
        source_path=_CONFIG_PATH,
        workspace=workspace,
    )
    peer = TypeScriptControlConsolePeer(
        node=Path(sys.executable),
        module=_CONFIG_PATH,
        workspace=workspace,
        configuration=configuration,
        tools=FakeTools(),
        environment=os.environ,
    )
    bridge = FakeBridge()
    peer._bridge = cast(Any, bridge)
    return peer, bridge


@pytest.mark.anyio
async def test__ControlConsolePeer__bounds_startup_child_failure(
    tmp_path: Path,
) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is unavailable")
    module = tmp_path / "failed-peer.mjs"
    module.write_text("process.exit(2);\n")
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    configuration = ControlConsoleConfiguration.load(
        source_path=_CONFIG_PATH,
        workspace=workspace,
    )
    peer = TypeScriptControlConsolePeer(
        node=Path(node),
        module=module,
        workspace=workspace,
        configuration=configuration,
        tools=FakeTools(),
        environment=os.environ,
    )

    with pytest.raises(
        ControlConsolePeerError, match="Pi peer failed to initialize"
    ):
        await peer.start()


@pytest.mark.anyio
async def test__ControlConsolePeer__preserves_stream_event_order() -> None:
    peer, bridge = _peer()

    async def connected() -> bool:
        return False

    events = peer.pi_prompt_stream("hello", connected)

    async def next_event() -> JsonObject:
        return await anext(events)

    first = asyncio.create_task(next_event())
    while not bridge.requests:
        await asyncio.sleep(0)
    params = cast(dict[str, object], bridge.requests[0][1])
    operation_id = cast(str, params["operationId"])
    peer._handle_event(
        {
            "operationId": operation_id,
            "kind": "event",
            "event": {"event": "text", "data": {"delta": "first"}},
        }
    )
    peer._handle_event(
        {
            "operationId": operation_id,
            "kind": "event",
            "event": {"event": "text", "data": {"delta": "second"}},
        }
    )
    peer._handle_event({"operationId": operation_id, "kind": "complete"})

    assert await first == {"event": "text", "data": {"delta": "first"}}
    assert await anext(events) == {
        "event": "text",
        "data": {"delta": "second"},
    }
    with pytest.raises(StopAsyncIteration):
        await anext(events)


@pytest.mark.anyio
async def test__ControlConsolePeer__cancels_during_start_request() -> None:
    peer, bridge = _peer()
    bridge.block_requests = True

    async def connected() -> bool:
        return False

    events = peer.pi_prompt_stream("hello", connected)
    pending = asyncio.create_task(anext(events))
    assert await asyncio.to_thread(bridge.request_entered.wait, 1.0)
    params = cast(dict[str, object], bridge.requests[0][1])
    operation_id = cast(str, params["operationId"])

    pending.cancel()
    with pytest.raises(asyncio.CancelledError):
        await pending
    bridge.request_release.set()

    assert bridge.notifications == [
        ("console.cancel", {"operationId": operation_id})
    ]


@pytest.mark.anyio
async def test__ControlConsolePeer__cancels_closed_stream() -> None:
    peer, bridge = _peer()

    async def connected() -> bool:
        return False

    events = peer.pi_prompt_stream("hello", connected)

    async def next_event() -> JsonObject:
        return await anext(events)

    first = asyncio.create_task(next_event())
    while not bridge.requests:
        await asyncio.sleep(0)
    params = cast(dict[str, object], bridge.requests[0][1])
    operation_id = cast(str, params["operationId"])
    peer._handle_event(
        {
            "operationId": operation_id,
            "kind": "event",
            "event": {"event": "text", "data": {"delta": "first"}},
        }
    )
    assert await first == {"event": "text", "data": {"delta": "first"}}

    await events.aclose()

    assert bridge.notifications == [
        ("console.cancel", {"operationId": operation_id})
    ]


@pytest.mark.anyio
async def test__ControlConsolePeer__propagates_child_exit_to_stream() -> None:
    peer, bridge = _peer()

    async def connected() -> bool:
        return False

    events = peer.openui_stream({}, connected)

    async def next_event() -> JsonObject:
        return await anext(events)

    pending = asyncio.create_task(next_event())
    while not bridge.requests:
        await asyncio.sleep(0)
    params = cast(dict[str, object], bridge.requests[0][1])
    operation_id = cast(str, params["operationId"])
    peer._handle_bridge_closed(BridgeError("child exited"))

    with pytest.raises(ControlConsolePeerError, match="bridge closed"):
        await pending
    assert bridge.notifications == [
        ("console.cancel", {"operationId": operation_id})
    ]


@pytest.mark.anyio
async def test__ControlConsolePeer__cancels_disconnected_stream() -> None:
    peer, bridge = _peer()

    async def disconnected() -> bool:
        return True

    assert [event async for event in peer.openui_stream({}, disconnected)] == []
    params = cast(dict[str, object], bridge.requests[0][1])
    assert bridge.notifications == [
        (
            "console.cancel",
            {"operationId": params["operationId"]},
        )
    ]


def test__ControlConsolePeer__executes_tool_callback_in_python() -> None:
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    configuration = ControlConsoleConfiguration.load(
        source_path=_CONFIG_PATH,
        workspace=workspace,
    )
    tools = FakeTools()
    peer = TypeScriptControlConsolePeer(
        node=Path(sys.executable),
        module=_CONFIG_PATH,
        workspace=workspace,
        configuration=configuration,
        tools=tools,
        environment=os.environ,
    )
    cancelled = threading.Event()

    result = peer._handle_tool_invoke(
        {
            "toolCallId": "call-1",
            "name": "projectkoios_workspace",
            "arguments": {},
        },
        cancelled,
    )

    assert result["isError"] is False
    assert tools.invocations == [
        ("projectkoios_workspace", "call-1", {}, False)
    ]


@pytest.mark.anyio
async def test__ControlConsolePeer__bounds_child_failure_and_shutdown() -> None:
    peer, bridge = _peer()
    bridge.failure = BridgeError("/Users/example/private/path")

    with pytest.raises(
        ControlConsolePeerError, match="Pi peer operation failed"
    ):
        await peer.pi_snapshot()

    await peer.close()
    assert bridge.closed
