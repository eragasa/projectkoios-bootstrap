from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

import pytest
from projectkoios.bootstrap.bridge.stdio import (
    BridgeCommand,
    BridgeError,
    BridgeProcess,
)

_PEER = r"""
import json, sys

def read():
    header = b""
    while not header.endswith(b"\r\n\r\n"):
        header += sys.stdin.buffer.read(1)
    length = int(header[:-4].split(b": ", 1)[1])
    return json.loads(sys.stdin.buffer.read(length))

def write(value):
    body = json.dumps(value, separators=(",", ":")).encode()
    header = f"Content-Length: {len(body)}\r\n\r\n".encode()
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()

first = read()
write({"jsonrpc":"2.0","id":first["id"],"result":{"protocolVersion":1,"capabilities":["taskContext.resolve"]}})
second = read()
write({"jsonrpc":"2.0","id":"callback","method":"python.double","params":21})
callback = read()
write({"jsonrpc":"2.0","id":second["id"],"result":{"callback":callback["result"]}})
third = read()
write({"jsonrpc":"2.0","id":third["id"],"result":{"accepted":True}})
"""


_EXIT_AFTER_INIT_PEER = r"""
import json, sys

def read():
    header = b""
    while not header.endswith(b"\r\n\r\n"):
        header += sys.stdin.buffer.read(1)
    length = int(header[:-4].split(b": ", 1)[1])
    return json.loads(sys.stdin.buffer.read(length))

def write(value):
    body = json.dumps(value, separators=(",", ":")).encode()
    header = f"Content-Length: {len(body)}\r\n\r\n".encode()
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()

first = read()
write({"jsonrpc":"2.0","id":first["id"],"result":{"protocolVersion":1,"capabilities":["events"]}})
"""


_NOTIFICATION_PEER = r"""
import json, sys

def read():
    header = b""
    while not header.endswith(b"\r\n\r\n"):
        header += sys.stdin.buffer.read(1)
    length = int(header[:-4].split(b": ", 1)[1])
    return json.loads(sys.stdin.buffer.read(length))

def write(value):
    body = json.dumps(value, separators=(",", ":")).encode()
    header = f"Content-Length: {len(body)}\r\n\r\n".encode()
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()

first = read()
write({"jsonrpc":"2.0","id":first["id"],"result":{"protocolVersion":1,"capabilities":["events"]}})
write({"jsonrpc":"2.0","method":"console.event","params":{"value":42}})
shutdown = read()
write({"jsonrpc":"2.0","id":shutdown["id"],"result":{"accepted":True}})
"""


_LATE_RESPONSE_PEER = r"""
import json, sys

def read():
    header = b""
    while not header.endswith(b"\r\n\r\n"):
        header += sys.stdin.buffer.read(1)
    length = int(header[:-4].split(b": ", 1)[1])
    return json.loads(sys.stdin.buffer.read(length))

def write(value):
    body = json.dumps(value, separators=(",", ":")).encode()
    header = f"Content-Length: {len(body)}\r\n\r\n".encode()
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()

first = read()
write({"jsonrpc":"2.0","id":first["id"],"result":{"protocolVersion":1,"capabilities":["events"]}})
timed_out = read()
cancel = read()
write({"jsonrpc":"2.0","id":timed_out["id"],"error":{"code":-32002,"message":"cancelled"}})
next_request = read()
write({"jsonrpc":"2.0","id":next_request["id"],"result":{"ok":True}})
shutdown = read()
write({"jsonrpc":"2.0","id":shutdown["id"],"result":{"accepted":True}})
"""


_STDERR_PEER = r"""
import json, sys

def read():
    header = b""
    while not header.endswith(b"\r\n\r\n"):
        header += sys.stdin.buffer.read(1)
    length = int(header[:-4].split(b": ", 1)[1])
    return json.loads(sys.stdin.buffer.read(length))

def write(value):
    body = json.dumps(value, separators=(",", ":")).encode()
    header = f"Content-Length: {len(body)}\r\n\r\n".encode()
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()

first = read()
sys.stderr.buffer.write(b"x" * (256 * 1024))
sys.stderr.buffer.flush()
write({"jsonrpc":"2.0","id":first["id"],"result":{"protocolVersion":1,"capabilities":["events"]}})
shutdown = read()
write({"jsonrpc":"2.0","id":shutdown["id"],"result":{"accepted":True}})
"""


_INBOUND_CANCELLATION_PEER = r"""
import json, sys

def read():
    header = b""
    while not header.endswith(b"\r\n\r\n"):
        header += sys.stdin.buffer.read(1)
    length = int(header[:-4].split(b": ", 1)[1])
    return json.loads(sys.stdin.buffer.read(length))

def write(value):
    body = json.dumps(value, separators=(",", ":")).encode()
    header = f"Content-Length: {len(body)}\r\n\r\n".encode()
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()

first = read()
write({"jsonrpc":"2.0","id":first["id"],"result":{"protocolVersion":1,"capabilities":["start"]}})
second = read()
write({"jsonrpc":"2.0","id":"tool-1","method":"python.tool.invoke","params":{}})
write({"jsonrpc":"2.0","method":"bridge.cancel","params":{"id":"tool-1"}})
callback = read()
write({"jsonrpc":"2.0","id":second["id"],"result":{"callbackError":callback["error"]["code"]}})
shutdown = read()
write({"jsonrpc":"2.0","id":shutdown["id"],"result":{"accepted":True}})
"""


_CANCELLATION_PEER = r"""
import json, pathlib, sys

def read():
    header = b""
    while not header.endswith(b"\r\n\r\n"):
        header += sys.stdin.buffer.read(1)
    length = int(header[:-4].split(b": ", 1)[1])
    return json.loads(sys.stdin.buffer.read(length))

def write(value):
    body = json.dumps(value, separators=(",", ":")).encode()
    header = f"Content-Length: {len(body)}\r\n\r\n".encode()
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()

first = read()
write({"jsonrpc":"2.0","id":first["id"],"result":{"protocolVersion":1,"capabilities":["taskContext.resolve"]}})
second = read()
cancel = read()
pathlib.Path(sys.argv[1]).write_text(cancel["method"])
"""


def _double(value: object) -> int:
    if type(value) is not int:
        raise TypeError("value must be an integer")
    return value * 2


def test__BridgeProcess__services_requests_in_both_directions() -> None:
    with BridgeProcess(
        BridgeCommand((sys.executable, "-c", _PEER)),
        environment=os.environ,
        handlers={"python.double": _double},
    ) as bridge:
        bridge.initialize(
            local_capabilities=("python.double",),
            required_capabilities=("taskContext.resolve",),
        )
        result = bridge.request("taskContext.resolve", {})

    assert result == {"callback": 42}


def test__BridgeProcess__reports_child_exit_without_active_request() -> None:
    closed = threading.Event()
    errors: list[str] = []

    def accept(error: BridgeError) -> None:
        errors.append(str(error))
        closed.set()

    with BridgeProcess(
        BridgeCommand((sys.executable, "-c", _EXIT_AFTER_INIT_PEER)),
        environment=os.environ,
        closed_handler=accept,
    ) as bridge:
        bridge.initialize(
            local_capabilities=("console.event",),
            required_capabilities=("events",),
        )
        assert closed.wait(timeout=1.0)

    assert errors == ["bridge input closed"]


def test__BridgeProcess__dispatches_notifications_without_active_request() -> (
    None
):
    received: list[object] = []
    ready = threading.Event()

    def accept(value: object) -> None:
        received.append(value)
        ready.set()

    with BridgeProcess(
        BridgeCommand((sys.executable, "-c", _NOTIFICATION_PEER)),
        environment=os.environ,
        handlers={"console.event": accept},
    ) as bridge:
        bridge.initialize(
            local_capabilities=("console.event",),
            required_capabilities=("events",),
        )
        assert ready.wait(timeout=1.0)

    assert received == [{"value": 42}]


def test__BridgeProcess__discards_late_cancelled_response() -> None:
    with BridgeProcess(
        BridgeCommand((sys.executable, "-c", _LATE_RESPONSE_PEER)),
        environment=os.environ,
    ) as bridge:
        bridge.initialize(
            local_capabilities=("console.event",),
            required_capabilities=("events",),
        )
        with pytest.raises(BridgeError, match="timed out"):
            bridge.request("stream.start", {}, timeout_seconds=0.01)
        assert bridge.request("project.get", {}) == {"ok": True}


def test__BridgeProcess__drains_stderr_beyond_retained_excerpt() -> None:
    with BridgeProcess(
        BridgeCommand((sys.executable, "-c", _STDERR_PEER)),
        environment=os.environ,
    ) as bridge:
        bridge.initialize(
            local_capabilities=("console.event",),
            required_capabilities=("events",),
            timeout_seconds=5.0,
        )
        assert 0 < len(bridge.stderr_text()) <= 2_000


def test__BridgeProcess__cancels_inbound_callback_without_deadlock() -> None:
    cancelled = threading.Event()

    def wait_for_cancellation(
        _params: object, cancellation: threading.Event
    ) -> object:
        assert cancellation.wait(timeout=1.0)
        cancelled.set()
        raise RuntimeError("cancelled callback stopped before commit")

    with BridgeProcess(
        BridgeCommand((sys.executable, "-c", _INBOUND_CANCELLATION_PEER)),
        environment=os.environ,
        cancellable_handlers={"python.tool.invoke": wait_for_cancellation},
    ) as bridge:
        bridge.initialize(
            local_capabilities=("python.tool.invoke",),
            required_capabilities=("start",),
        )
        result = bridge.request("start", {})

    assert result == {"callbackError": -32002}
    assert cancelled.is_set()


def test__BridgeProcess__sends_cancellation_on_timeout(tmp_path: Path) -> None:
    marker = tmp_path / "cancelled"
    with BridgeProcess(
        BridgeCommand((sys.executable, "-c", _CANCELLATION_PEER, str(marker))),
        environment=os.environ,
    ) as bridge:
        bridge.initialize(
            local_capabilities=("taskContext.compose",),
            required_capabilities=("taskContext.resolve",),
        )
        with pytest.raises(BridgeError, match="timed out"):
            bridge.request("taskContext.resolve", {}, timeout_seconds=0.01)

    assert marker.read_text(encoding="utf-8") == "bridge.cancel"
