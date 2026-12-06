from __future__ import annotations

import os
import sys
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
