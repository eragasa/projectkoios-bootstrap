"""Bounded full-duplex JSON-RPC framing over a child process's stdio."""

from __future__ import annotations

import json
import queue
import subprocess
import threading
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, BinaryIO, cast

BRIDGE_PROTOCOL_VERSION = 1
_MAX_FRAME_BYTES = 64 * 1024 * 1024
_MAX_HEADER_BYTES = 8 * 1024
_MAX_ERROR_BYTES = 2_000
_MAX_INBOUND_REQUESTS = 8

BridgeHandler = Callable[[object], object]
CancellableBridgeHandler = Callable[[object, threading.Event], object]
BridgeRequestId = int | str


class BridgeError(RuntimeError):
    """The bridge transport or remote peer failed."""


BridgeCloseHandler = Callable[[BridgeError], None]


@dataclass(frozen=True, slots=True)
class BridgeCommand:
    """One explicit bridge child-process command."""

    arguments: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.arguments or any(
            type(value) is not str or not value for value in self.arguments
        ):
            raise ValueError(
                "bridge command arguments must be nonempty strings"
            )


class BridgeProcess:
    """Exchange requests in either direction over one framed stdio channel."""

    def __init__(
        self,
        command: BridgeCommand,
        *,
        environment: Mapping[str, str],
        handlers: Mapping[str, BridgeHandler] | None = None,
        cancellable_handlers: Mapping[str, CancellableBridgeHandler]
        | None = None,
        closed_handler: BridgeCloseHandler | None = None,
    ) -> None:
        self._process = subprocess.Popen(  # noqa: S603
            command.arguments,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=dict(environment),
        )
        if self._process.stdin is None or self._process.stdout is None:
            raise BridgeError("bridge pipes are unavailable")
        self._stdin = self._process.stdin
        self._messages: queue.Queue[object] = queue.Queue()
        self._handlers = dict(handlers or {})
        self._cancellable_handlers = dict(cancellable_handlers or {})
        overlap = set(self._handlers) & set(self._cancellable_handlers)
        if overlap:
            raise ValueError("bridge handler methods must be unique")
        self._closed_handler = closed_handler
        self._next_id = 1
        self._write_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._cancelled_ids: set[int] = set()
        self._active_inbound: dict[BridgeRequestId, threading.Event] = {}
        self._closed_notified = False
        self._stderr = bytearray()
        self._reader = threading.Thread(
            target=self._read_messages,
            args=(self._process.stdout,),
            daemon=True,
        )
        self._error_reader = threading.Thread(
            target=self._read_errors,
            args=(self._process.stderr,),
            daemon=True,
        )
        self._reader.start()
        self._error_reader.start()

    def initialize(
        self,
        *,
        local_capabilities: Sequence[str],
        required_capabilities: Sequence[str],
        timeout_seconds: float = 10.0,
    ) -> None:
        """Negotiate the exact protocol version and named capabilities."""
        if any(
            type(value) is not str or not value for value in local_capabilities
        ):
            raise ValueError(
                "local bridge capabilities must be nonempty strings"
            )
        if any(
            type(value) is not str or not value
            for value in required_capabilities
        ):
            raise ValueError(
                "required bridge capabilities must be nonempty strings"
            )
        value = self.request(
            "bridge.initialize",
            {
                "protocolVersion": BRIDGE_PROTOCOL_VERSION,
                "capabilities": list(local_capabilities),
            },
            timeout_seconds=timeout_seconds,
        )
        if not isinstance(value, dict):
            raise BridgeError("bridge initialization response is invalid")
        if value.get("protocolVersion") != BRIDGE_PROTOCOL_VERSION:
            raise BridgeError("bridge protocol version does not match")
        capabilities = value.get("capabilities")
        if not isinstance(capabilities, list) or not all(
            type(item) is str for item in capabilities
        ):
            raise BridgeError("bridge capabilities are invalid")
        missing = [
            capability
            for capability in required_capabilities
            if capability not in capabilities
        ]
        if missing:
            raise BridgeError(
                f"bridge lacks required capabilities: {', '.join(missing)}"
            )

    def request(
        self,
        method: str,
        params: object,
        *,
        timeout_seconds: float = 30.0,
    ) -> object:
        """Send one request while continuing to service inbound requests."""
        if type(method) is not str or not method:
            raise ValueError("bridge method must be a nonempty string")
        if timeout_seconds <= 0:
            raise ValueError("bridge timeout must be positive")
        request_id = self._next_id
        self._next_id += 1
        self._write_message(
            {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": method,
                "params": params,
            }
        )
        deadline = time.monotonic() + timeout_seconds
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self._cancel_request(request_id)
                raise BridgeError(f"bridge request timed out: {method}")
            try:
                message = self._messages.get(timeout=remaining)
            except queue.Empty as error:
                self._cancel_request(request_id)
                raise BridgeError(
                    f"bridge request timed out: {method}"
                ) from error
            if isinstance(message, BaseException):
                raise BridgeError(str(message)) from message
            if message is None:
                detail = self.stderr_text()
                suffix = f": {detail}" if detail else ""
                raise BridgeError(f"bridge closed before responding{suffix}")
            if not isinstance(message, dict):
                raise BridgeError("bridge message is not an object")
            if "method" in message:
                self._handle_inbound_request(message)
                continue
            response_id = message.get("id")
            if response_id != request_id:
                if type(response_id) is int and self._take_cancelled(
                    response_id
                ):
                    continue
                raise BridgeError("bridge returned an unexpected response id")
            remote_error = message.get("error")
            if remote_error is not None:
                if (
                    isinstance(remote_error, dict)
                    and type(remote_error.get("message")) is str
                ):
                    raise BridgeError(str(remote_error["message"]))
                raise BridgeError("bridge request failed")
            if "result" not in message:
                raise BridgeError("bridge response is missing its result")
            return message["result"]

    def notify(self, method: str, params: object) -> None:
        """Send one bounded notification without waiting for a response."""
        if type(method) is not str or not method:
            raise ValueError("bridge method must be a nonempty string")
        self._write_message(
            {"jsonrpc": "2.0", "method": method, "params": params}
        )

    def close(self) -> None:
        """Dispose the child without leaving an independent runtime."""
        with self._state_lock:
            cancellations = tuple(self._active_inbound.values())
        for cancellation in cancellations:
            cancellation.set()
        if self._process.poll() is None:
            try:
                self.request("bridge.shutdown", {}, timeout_seconds=2.0)
            except BridgeError, BrokenPipeError, OSError:
                pass
        if self._process.poll() is None:
            self._process.terminate()
            try:
                self._process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                self._process.kill()
                self._process.wait(timeout=2.0)
        try:
            self._stdin.close()
        except OSError:
            pass

    def stderr_text(self) -> str:
        """Return a bounded diagnostic excerpt from the child."""
        with self._state_lock:
            value = bytes(self._stderr)
        return value.decode("utf-8", errors="replace").strip()

    def __enter__(self) -> BridgeProcess:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _handle_inbound_request(self, message: dict[str, Any]) -> None:
        method = message.get("method")
        if type(method) is not str or "params" not in message:
            raise BridgeError("bridge inbound request is malformed")
        if method == "bridge.cancel" and "id" not in message:
            params = message["params"]
            if not isinstance(params, dict):
                raise BridgeError("bridge cancellation is malformed")
            request_id = params.get("id")
            if type(request_id) not in (int, str):
                raise BridgeError("bridge cancellation is malformed")
            request_key = cast(BridgeRequestId, request_id)
            with self._state_lock:
                cancellation = self._active_inbound.get(request_key)
            if cancellation is not None:
                cancellation.set()
            return
        if "id" not in message:
            handler = self._handlers.get(method)
            if handler is not None:
                handler(message["params"])
            return
        request_id = message["id"]
        if type(request_id) not in (int, str):
            raise BridgeError("bridge inbound request id is malformed")
        handler = self._handlers.get(method)
        cancellable_handler = self._cancellable_handlers.get(method)
        if handler is None and cancellable_handler is None:
            self._write_message(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32601,
                        "message": f"unknown bridge method: {method}",
                    },
                }
            )
            return
        with self._state_lock:
            if len(self._active_inbound) >= _MAX_INBOUND_REQUESTS:
                self._write_message(
                    {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32003,
                            "message": (
                                "bridge inbound in-flight limit exceeded"
                            ),
                        },
                    }
                )
                return
            if request_id in self._active_inbound:
                raise BridgeError("bridge inbound request id is duplicated")
            cancellation = threading.Event()
            self._active_inbound[request_id] = cancellation
        worker = threading.Thread(
            target=self._run_inbound_request,
            args=(
                request_id,
                message["params"],
                handler,
                cancellable_handler,
                cancellation,
            ),
            daemon=True,
        )
        worker.start()

    def _run_inbound_request(
        self,
        request_id: BridgeRequestId,
        params: object,
        handler: BridgeHandler | None,
        cancellable_handler: CancellableBridgeHandler | None,
        cancellation: threading.Event,
    ) -> None:
        try:
            if cancellable_handler is not None:
                result = cancellable_handler(params, cancellation)
            else:
                assert handler is not None
                result = handler(params)
            if cancellation.is_set():
                self._write_message(
                    {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32002,
                            "message": "bridge request cancelled",
                        },
                    }
                )
            else:
                self._write_message(
                    {"jsonrpc": "2.0", "id": request_id, "result": result}
                )
        except Exception as error:  # boundary converts domain failures
            self._write_message(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32002 if cancellation.is_set() else -32000,
                        "message": (
                            "bridge request cancelled"
                            if cancellation.is_set()
                            else str(error)
                        ),
                    },
                }
            )
        finally:
            with self._state_lock:
                self._active_inbound.pop(request_id, None)

    def _cancel_request(self, request_id: int) -> None:
        with self._state_lock:
            self._cancelled_ids.add(request_id)
            while len(self._cancelled_ids) > 1_024:
                self._cancelled_ids.remove(min(self._cancelled_ids))
        try:
            self._write_message(
                {
                    "jsonrpc": "2.0",
                    "method": "bridge.cancel",
                    "params": {"id": request_id},
                }
            )
        except BridgeError, BrokenPipeError, OSError:
            pass

    def _write_message(self, message: object) -> None:
        body = json.dumps(
            message,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
        if len(body) > _MAX_FRAME_BYTES:
            raise BridgeError("bridge frame exceeds its byte limit")
        header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
        with self._write_lock:
            self._stdin.write(header + body)
            self._stdin.flush()

    def _read_messages(self, stream: BinaryIO) -> None:
        try:
            while True:
                header = _read_header(stream)
                if header is None:
                    error = BridgeError("bridge input closed")
                    self._messages.put(None)
                    self._notify_closed(error)
                    return
                length = _content_length(header)
                body = _read_exact(stream, length)
                message = _decode_message(body)
                if "method" in message:
                    self._handle_inbound_request(message)
                elif type(message.get("id")) is int and self._take_cancelled(
                    message["id"]
                ):
                    continue
                else:
                    self._messages.put(message)
        except BaseException as error:
            bridge_error = (
                error
                if isinstance(error, BridgeError)
                else BridgeError(str(error))
            )
            self._messages.put(bridge_error)
            self._notify_closed(bridge_error)

    def _read_errors(self, stream: BinaryIO | None) -> None:
        if stream is None:
            return
        while True:
            chunk = stream.read(512)
            if not chunk:
                return
            with self._state_lock:
                remaining = _MAX_ERROR_BYTES - len(self._stderr)
                if remaining > 0:
                    self._stderr.extend(chunk[:remaining])

    def _take_cancelled(self, request_id: int) -> bool:
        with self._state_lock:
            if request_id not in self._cancelled_ids:
                return False
            self._cancelled_ids.remove(request_id)
            return True

    def _notify_closed(self, error: BridgeError) -> None:
        with self._state_lock:
            if self._closed_notified:
                return
            self._closed_notified = True
        if self._closed_handler is not None:
            self._closed_handler(error)


def _read_header(stream: BinaryIO) -> bytes | None:
    header = bytearray()
    while True:
        value = stream.read(1)
        if not value:
            return None if not header else _raise("truncated bridge header")
        header.extend(value)
        if len(header) > _MAX_HEADER_BYTES:
            raise BridgeError("bridge header exceeds its byte limit")
        if header.endswith(b"\r\n\r\n"):
            return bytes(header[:-4])


def _content_length(header: bytes) -> int:
    prefix = b"Content-Length: "
    if not header.lower().startswith(prefix.lower()) or b"\r\n" in header:
        raise BridgeError("bridge header is malformed")
    raw = header[len(prefix) :]
    if not raw.isdigit():
        raise BridgeError("bridge content length is malformed")
    length = int(raw)
    if length < 1 or length > _MAX_FRAME_BYTES:
        raise BridgeError("bridge frame length is invalid")
    return length


def _read_exact(stream: BinaryIO, length: int) -> bytes:
    result = bytearray()
    while len(result) < length:
        chunk = stream.read(length - len(result))
        if not chunk:
            raise BridgeError("truncated bridge frame")
        result.extend(chunk)
    return bytes(result)


def _decode_message(body: bytes) -> dict[str, Any]:
    def reject_duplicates(pairs: Sequence[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise BridgeError(f"duplicate bridge object key: {key}")
            result[key] = value
        return result

    try:
        value = json.loads(
            body.decode("utf-8"),
            object_pairs_hook=reject_duplicates,
            parse_constant=lambda value: _raise(
                f"nonstandard bridge number is forbidden: {value}"
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise BridgeError("bridge frame is not valid JSON") from error
    if not isinstance(value, dict) or value.get("jsonrpc") != "2.0":
        raise BridgeError("bridge message is malformed")
    if "method" in value:
        if (
            type(value.get("method")) is not str
            or "params" not in value
            or "result" in value
            or "error" in value
        ):
            raise BridgeError("bridge request is malformed")
        if "id" in value and type(value["id"]) not in (int, str):
            raise BridgeError("bridge request id is malformed")
        return value
    if (
        "id" not in value
        or type(value["id"]) not in (int, str)
        or (("result" in value) == ("error" in value))
    ):
        raise BridgeError("bridge response is malformed")
    if "error" in value:
        remote_error = value["error"]
        if (
            not isinstance(remote_error, dict)
            or type(remote_error.get("code")) is not int
            or type(remote_error.get("message")) is not str
        ):
            raise BridgeError("bridge error response is malformed")
    return value


def _raise(message: str) -> Any:
    raise BridgeError(message)
