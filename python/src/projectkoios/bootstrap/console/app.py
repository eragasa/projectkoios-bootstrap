"""FastAPI application authority for the loopback control console."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any, cast

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from projectkoios.bootstrap.console.collaboration import (
    CollaborationApplication,
    CollaborationError,
)
from projectkoios.bootstrap.console.config import ControlConsoleConfiguration
from projectkoios.bootstrap.console.peer import (
    ControlConsolePeer,
    ControlConsolePeerError,
    JsonObject,
)
from projectkoios.bootstrap.console.task_management import (
    TaskConflictError,
    TaskManagementApplication,
    TaskManagementError,
    TaskMutationError,
    TaskNotFoundError,
    TaskValidationError,
)
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext
from starlette.types import ASGIApp, Message, Receive, Scope, Send

_LOGGER = logging.getLogger(__name__)


class StaticSecurityHeadersMiddleware:
    """Preserve bounded static-asset CORS and content-type protections."""

    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(
        self, scope: Scope, receive: Receive, send: Send
    ) -> None:
        async def protected_send(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                names = {name.lower() for name, _value in headers}
                if b"x-content-type-options" not in names:
                    headers.append((b"x-content-type-options", b"nosniff"))
                if (
                    scope["type"] == "http"
                    and not str(scope.get("path", "")).startswith("/api/")
                    and b"access-control-allow-origin" not in names
                ):
                    headers.append((b"access-control-allow-origin", b"*"))
                message = {**message, "headers": headers}
            await send(message)

        await self._app(scope, receive, protected_send)


class BoundedApiMiddleware:
    """Reject cross-origin and oversized mutations before route execution."""

    def __init__(
        self,
        app: ASGIApp,
        *,
        allowed_origins: frozenset[str],
        max_request_bytes: int,
        request_timeout_seconds: float,
    ) -> None:
        self._app = app
        self._allowed_origins = allowed_origins
        self._max_request_bytes = max_request_bytes
        self._request_timeout_seconds = request_timeout_seconds

    async def __call__(
        self, scope: Scope, receive: Receive, send: Send
    ) -> None:
        if (
            scope["type"] != "http"
            or scope.get("method") != "POST"
            or not str(scope.get("path", "")).startswith("/api/")
        ):
            await self._app(scope, receive, send)
            return
        headers = {
            key.decode("latin-1").lower(): value.decode("latin-1")
            for key, value in scope.get("headers", [])
        }
        origin = headers.get("origin")
        if origin is not None and origin not in self._allowed_origins:
            await _json_asgi(
                send,
                403,
                {"error": "Cross-origin API mutation is not allowed"},
            )
            return
        content_length = headers.get("content-length")
        if content_length is not None:
            try:
                parsed_length = int(content_length)
                if parsed_length < 0:
                    raise ValueError
                if parsed_length > self._max_request_bytes:
                    await _json_asgi(
                        send, 413, {"error": "Request body exceeds the limit"}
                    )
                    return
            except ValueError:
                await _json_asgi(
                    send, 400, {"error": "Content-Length is invalid"}
                )
                return
        body = bytearray()
        deadline = time.monotonic() + self._request_timeout_seconds
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                await _json_asgi(send, 408, {"error": "Request body timed out"})
                return
            try:
                message = await asyncio.wait_for(receive(), timeout=remaining)
            except TimeoutError:
                await _json_asgi(send, 408, {"error": "Request body timed out"})
                return
            if message["type"] == "http.disconnect":
                return
            if message["type"] != "http.request":
                continue
            body.extend(message.get("body", b""))
            if len(body) > self._max_request_bytes:
                await _json_asgi(
                    send, 413, {"error": "Request body exceeds the limit"}
                )
                return
            if not message.get("more_body", False):
                break
        replayed = False

        async def replay() -> Message:
            nonlocal replayed
            if replayed:
                return await receive()
            replayed = True
            return {
                "type": "http.request",
                "body": bytes(body),
                "more_body": False,
            }

        await self._app(scope, replay, send)


async def _json_asgi(send: Send, status: int, value: JsonObject) -> None:
    body = json.dumps(value, separators=(",", ":")).encode("utf-8")
    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode("ascii")),
                (b"x-content-type-options", b"nosniff"),
            ],
        }
    )
    await send({"type": "http.response.body", "body": body})


def create_control_console_app(
    *,
    workspace: RepositoryWorkspaceContext,
    configuration: ControlConsoleConfiguration,
    tasks: TaskManagementApplication,
    collaboration: CollaborationApplication,
    peer: ControlConsolePeer,
) -> FastAPI:
    """Compose one FastAPI server from the immutable workspace and peer."""

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        await asyncio.to_thread(tasks.project)
        await peer.start()
        try:
            yield
        finally:
            await peer.close()

    app = FastAPI(
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=lifespan,
    )
    app.state.workspace = workspace
    app.add_middleware(StaticSecurityHeadersMiddleware)
    app.add_middleware(
        BoundedApiMiddleware,
        allowed_origins=configuration.allowed_origins,
        max_request_bytes=configuration.server.max_request_bytes,
        request_timeout_seconds=(configuration.server.request_timeout_seconds),
    )

    @app.exception_handler(TaskManagementError)
    async def task_failure(
        _request: Request, error: TaskManagementError
    ) -> JSONResponse:
        _LOGGER.exception(
            "control-console task operation failed", exc_info=error
        )
        return JSONResponse(
            status_code=500,
            content={"error": "Task-management operation failed"},
        )

    @app.exception_handler(CollaborationError)
    async def collaboration_failure(
        _request: Request, error: CollaborationError
    ) -> JSONResponse:
        _LOGGER.exception(
            "control-console collaboration operation failed", exc_info=error
        )
        return JSONResponse(
            status_code=500,
            content={"error": "Collaboration operation failed"},
        )

    @app.exception_handler(ControlConsolePeerError)
    async def peer_failure(
        _request: Request, error: ControlConsolePeerError
    ) -> JSONResponse:
        _LOGGER.exception(
            "control-console peer operation failed", exc_info=error
        )
        return JSONResponse(
            status_code=500,
            content={"error": "Control-console operation failed"},
        )

    @app.get("/api/project")
    async def project() -> JsonObject:
        return await asyncio.to_thread(tasks.project)

    @app.get("/api/task", response_model=None)
    async def task(request: Request) -> JSONResponse | JsonObject:
        task_id = request.query_params.get("task", "")
        if not task_id:
            return JSONResponse(
                status_code=400, content={"error": "task is required"}
            )
        try:
            return await asyncio.to_thread(tasks.task, task_id)
        except TaskNotFoundError:
            return JSONResponse(
                status_code=404, content={"error": "task does not exist"}
            )

    @app.get("/api/task/edit", response_model=None)
    async def editable_task(request: Request) -> JSONResponse | JsonObject:
        task_id = request.query_params.get("task", "")
        if not task_id:
            return _bad_request("task is required")
        try:
            return await asyncio.to_thread(tasks.editable_task, task_id)
        except TaskNotFoundError:
            return JSONResponse(
                status_code=404, content={"error": "task does not exist"}
            )

    @app.post("/api/task/edit", response_model=None)
    async def edit_task(request: Request) -> JSONResponse | JsonObject:
        body = await _request_object(request)
        if body is None or set(body) != {"taskId", "sourceDigest", "task"}:
            return _bad_request("task edit contains unsupported fields")
        task_id = body.get("taskId")
        source_digest = body.get("sourceDigest")
        task_value = body.get("task")
        if (
            type(task_id) is not str
            or type(source_digest) is not str
            or type(task_value) is not dict
        ):
            return _bad_request("task edit fields are invalid")
        try:
            return await asyncio.to_thread(
                tasks.edit_task,
                task_id=task_id,
                source_digest=source_digest,
                task=cast(JsonObject, task_value),
            )
        except TaskNotFoundError:
            return JSONResponse(
                status_code=404, content={"error": "task does not exist"}
            )
        except TaskConflictError as error:
            return JSONResponse(status_code=409, content={"error": str(error)})
        except TaskValidationError as error:
            return JSONResponse(status_code=400, content={"error": str(error)})
        except TaskMutationError as error:
            _LOGGER.exception("task edit failed", exc_info=error)
            return JSONResponse(
                status_code=500, content={"error": "Task edit failed"}
            )

    @app.get("/api/collaboration")
    async def collaboration_snapshot() -> JsonObject:
        return await asyncio.to_thread(collaboration.snapshot)

    @app.get("/api/pi/session")
    async def pi_snapshot() -> JsonObject:
        return await peer.pi_snapshot()

    @app.post("/api/pi/session", response_model=None)
    async def pi_session(request: Request) -> JSONResponse | JsonObject:
        body = await _request_object(request)
        if body is None:
            return _bad_request("Pi session request must be a JSON object")
        action = body.get("action")
        allowed = {"action", "sessionId"} if action == "resume" else {"action"}
        if set(body) - allowed:
            return _bad_request(
                "Pi session request contains unsupported fields"
            )
        try:
            if action == "create":
                return await peer.pi_create()
            if action == "resume" and type(body.get("sessionId")) is str:
                return await peer.pi_resume(cast(str, body["sessionId"]))
            return _bad_request("Pi session action must be create or resume")
        except ControlConsolePeerError as error:
            return _peer_public_error(error)

    @app.post("/api/pi/session/abort", response_model=None)
    async def pi_abort(request: Request) -> JSONResponse | JsonObject:
        raw = await request.body()
        if raw and _strict_json_object(raw) != {}:
            return _bad_request("Pi session abort request must be empty")
        try:
            return await peer.pi_abort()
        except ControlConsolePeerError as error:
            return _peer_public_error(error)

    @app.post("/api/pi/session/prompt", response_model=None)
    async def pi_prompt(request: Request) -> JSONResponse | StreamingResponse:
        body = await _request_object(request)
        if body is None or set(body) != {"text"}:
            return _bad_request("Pi session prompt contains unsupported fields")
        text = body.get("text")
        if type(text) is not str or not text.strip():
            return _bad_request("Pi session prompt text is required")
        if len(text) > configuration.peer.pi_session.max_prompt_characters:
            return JSONResponse(
                status_code=413,
                content={
                    "error": "Pi session prompt exceeds the configured limit"
                },
            )
        return _sse_response(
            peer.pi_prompt_stream(text, request.is_disconnected),
            public_error="Pi session prompt failed",
        )

    @app.get("/api/task/openui", response_model=None)
    async def task_openui(
        request: Request,
    ) -> JSONResponse | StreamingResponse:
        task_id = request.query_params.get("task", "")
        if not task_id:
            return _bad_request("task is required")
        try:
            snapshot = await asyncio.to_thread(tasks.task, task_id)
        except TaskNotFoundError:
            return JSONResponse(
                status_code=404, content={"error": "task does not exist"}
            )
        return _sse_response(
            peer.openui_stream(snapshot, request.is_disconnected),
            public_error="OpenUI generation failed",
        )

    if not configuration.web.build_directory.is_dir():
        raise RuntimeError("built React assets are unavailable")
    app.mount(
        "/",
        StaticFiles(
            directory=configuration.web.build_directory,
            html=True,
            check_dir=True,
        ),
        name="web",
    )
    return app


def _sse_response(
    events: AsyncIterator[JsonObject], *, public_error: str
) -> StreamingResponse:
    async def stream() -> AsyncIterator[bytes]:
        try:
            async for value in events:
                event = value.get("event")
                data = value.get("data")
                if type(event) is not str or not isinstance(data, dict):
                    raise ControlConsolePeerError(
                        "Pi peer SSE event is invalid"
                    )
                payload = json.dumps(
                    data,
                    ensure_ascii=False,
                    allow_nan=False,
                    separators=(",", ":"),
                )
                yield f"event: {event}\ndata: {payload}\n\n".encode()
        except ControlConsolePeerError as error:
            _LOGGER.exception("control-console stream failed", exc_info=error)
            payload = json.dumps(
                {"message": public_error}, separators=(",", ":")
            )
            yield f"event: error\ndata: {payload}\n\n".encode()

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


async def _request_object(request: Request) -> JsonObject | None:
    return _strict_json_object(await request.body())


def _strict_json_object(source: bytes) -> JsonObject | None:
    def unique(pairs: list[tuple[str, object]]) -> JsonObject:
        result: JsonObject = {}
        for name, value in pairs:
            if name in result:
                raise ValueError("duplicate JSON field")
            result[name] = value
        return result

    def reject_constant(_value: str) -> object:
        raise ValueError("nonstandard JSON number")

    try:
        value: Any = json.loads(
            source.decode("utf-8"),
            object_pairs_hook=unique,
            parse_constant=reject_constant,
        )
    except UnicodeError, json.JSONDecodeError, ValueError:
        return None
    return value if type(value) is dict else None


def _bad_request(message: str) -> JSONResponse:
    return JSONResponse(status_code=400, content={"error": message})


def _is_not_found(error: ControlConsolePeerError) -> bool:
    return str(error).startswith("not-found:")


def _peer_public_error(error: ControlConsolePeerError) -> JSONResponse:
    message = str(error)
    if message.startswith("not-found:"):
        return JSONResponse(
            status_code=404, content={"error": message.split(":", 1)[1]}
        )
    if message.startswith("conflict:"):
        return JSONResponse(
            status_code=409, content={"error": message.split(":", 1)[1]}
        )
    if message.startswith("invalid:"):
        return JSONResponse(
            status_code=400, content={"error": message.split(":", 1)[1]}
        )
    raise error


__all__ = [
    "BoundedApiMiddleware",
    "StaticSecurityHeadersMiddleware",
    "create_control_console_app",
]
