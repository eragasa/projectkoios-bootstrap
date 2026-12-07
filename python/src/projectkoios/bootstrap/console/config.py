"""Validate bounded control-console application configuration."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Final, cast

from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceContext,
)
from projectkoios.docs.validator import JsonObject

_DEFAULT_MAX_REQUEST_BYTES: Final = 64 * 1024
_DEFAULT_REQUEST_TIMEOUT_SECONDS: Final = 30.0
_DEFAULT_STREAM_TIMEOUT_SECONDS: Final = 600.0


class ControlConsoleConfigurationError(ValueError):
    """Report invalid control-console application configuration."""


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleServerConfiguration:
    """Hold the literal loopback HTTP and request bounds."""

    host: str
    port: int
    max_request_bytes: int
    request_timeout_seconds: float
    stream_timeout_seconds: float


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleWebConfiguration:
    """Hold static-client and local-development configuration."""

    development_port: int
    build_directory: Path


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleTaskConfiguration:
    """Hold bounded Python task-catalog, edit, and review limits."""

    max_document_bytes: int
    max_documents: int
    max_diff_bytes: int


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleRepositoryToolConfiguration:
    """Hold Python repository-tool containment and output limits."""

    max_path_characters: int
    max_file_bytes: int
    max_write_bytes: int
    max_result_characters: int
    max_search_files: int
    max_search_results: int
    max_read_lines: int
    max_git_bytes: int


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsolePeerConfiguration:
    """Hold bounded Pi SDK peer limits transferred by Python."""

    max_openui_response_characters: int
    max_openui_retries: int
    max_prompt_characters: int
    max_event_characters: int
    max_transcript_entries: int
    max_sessions: int

    def to_mapping(self) -> dict[str, object]:
        """Return the exact TypeScript peer configuration projection."""
        return {
            "openui": {
                "maxResponseCharacters": self.max_openui_response_characters,
                "maxRetries": self.max_openui_retries,
            },
            "piSession": {
                "maxPromptCharacters": self.max_prompt_characters,
                "maxEventCharacters": self.max_event_characters,
                "maxTranscriptEntries": self.max_transcript_entries,
                "maxSessions": self.max_sessions,
            },
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleConfiguration:
    """Hold all reviewed FastAPI and peer application configuration."""

    source_path: Path
    server: ControlConsoleServerConfiguration
    web: ControlConsoleWebConfiguration
    tasks: ControlConsoleTaskConfiguration
    repository_tools: ControlConsoleRepositoryToolConfiguration
    peer: ControlConsolePeerConfiguration

    @classmethod
    def load(
        cls,
        *,
        source_path: Path,
        workspace: RepositoryWorkspaceContext,
    ) -> ControlConsoleConfiguration:
        """Load strict bounded values from the reviewed repository file."""
        source = source_path.resolve(strict=True)
        if not source.is_file() or not source.is_relative_to(
            workspace.worktree.root
        ):
            raise ControlConsoleConfigurationError(
                "control-console configuration must be a contained file"
            )
        values = _json_object(source)
        _exact_fields(
            values,
            {
                "workspace",
                "repositoryRoot",
                "server",
                "web",
                "documents",
                "repositoryTools",
                "openui",
                "piSession",
            },
            "control-console configuration",
        )
        server = _mapping(values, "server")
        web = _mapping(values, "web")
        documents = _mapping(values, "documents")
        repository_tools = _mapping(values, "repositoryTools")
        openui = _mapping(values, "openui")
        pi_session = _mapping(values, "piSession")
        _exact_fields(
            server,
            {
                "host",
                "port",
                "maxRequestBytes",
                "requestTimeoutSeconds",
                "streamTimeoutSeconds",
            },
            "server",
        )
        _exact_fields(web, {"developmentPort", "buildDirectory"}, "web")
        _exact_fields(
            documents,
            {
                "configurationPath",
                "maxDocumentBytes",
                "maxDocuments",
                "maxDiffBytes",
            },
            "documents",
        )
        _exact_fields(
            repository_tools,
            {
                "maxPathCharacters",
                "maxFileBytes",
                "maxWriteBytes",
                "maxResultCharacters",
                "maxSearchFiles",
                "maxSearchResults",
                "maxReadLines",
                "maxGitBytes",
            },
            "repositoryTools",
        )
        _exact_fields(openui, {"maxResponseCharacters", "maxRetries"}, "openui")
        _exact_fields(
            pi_session,
            {
                "maxPromptCharacters",
                "maxEventCharacters",
                "maxTranscriptEntries",
                "maxSessions",
            },
            "piSession",
        )
        host = _text(server, "host")
        if host != "127.0.0.1":
            raise ControlConsoleConfigurationError(
                "control console must bind literal IPv4 loopback"
            )
        build_relative = _relative_path(
            _text(web, "buildDirectory"), "web build directory"
        )
        build_directory = (source.parent / build_relative).resolve(strict=False)
        if not build_directory.is_relative_to(workspace.worktree.root):
            raise ControlConsoleConfigurationError(
                "web build directory escapes the worktree"
            )
        return cls(
            source_path=source,
            server=ControlConsoleServerConfiguration(
                host=host,
                port=_integer(server, "port", minimum=1, maximum=65_535),
                max_request_bytes=_optional_integer(
                    server,
                    "maxRequestBytes",
                    default=_DEFAULT_MAX_REQUEST_BYTES,
                    minimum=1,
                    maximum=1024 * 1024,
                ),
                request_timeout_seconds=_optional_number(
                    server,
                    "requestTimeoutSeconds",
                    default=_DEFAULT_REQUEST_TIMEOUT_SECONDS,
                    minimum=0.1,
                    maximum=300.0,
                ),
                stream_timeout_seconds=_optional_number(
                    server,
                    "streamTimeoutSeconds",
                    default=_DEFAULT_STREAM_TIMEOUT_SECONDS,
                    minimum=1.0,
                    maximum=3600.0,
                ),
            ),
            web=ControlConsoleWebConfiguration(
                development_port=_integer(
                    web, "developmentPort", minimum=1, maximum=65_535
                ),
                build_directory=build_directory,
            ),
            tasks=ControlConsoleTaskConfiguration(
                max_document_bytes=_integer(
                    documents, "maxDocumentBytes", minimum=1
                ),
                max_documents=_integer(documents, "maxDocuments", minimum=1),
                max_diff_bytes=_integer(documents, "maxDiffBytes", minimum=1),
            ),
            repository_tools=ControlConsoleRepositoryToolConfiguration(
                max_path_characters=_integer(
                    repository_tools,
                    "maxPathCharacters",
                    minimum=1,
                    maximum=4_096,
                ),
                max_file_bytes=_integer(
                    repository_tools,
                    "maxFileBytes",
                    minimum=1,
                    maximum=16 * 1024 * 1024,
                ),
                max_write_bytes=_integer(
                    repository_tools,
                    "maxWriteBytes",
                    minimum=1,
                    maximum=16 * 1024 * 1024,
                ),
                max_result_characters=_integer(
                    repository_tools,
                    "maxResultCharacters",
                    minimum=1,
                    maximum=1024 * 1024,
                ),
                max_search_files=_integer(
                    repository_tools,
                    "maxSearchFiles",
                    minimum=1,
                    maximum=100_000,
                ),
                max_search_results=_integer(
                    repository_tools,
                    "maxSearchResults",
                    minimum=1,
                    maximum=10_000,
                ),
                max_read_lines=_integer(
                    repository_tools,
                    "maxReadLines",
                    minimum=1,
                    maximum=100_000,
                ),
                max_git_bytes=_integer(
                    repository_tools,
                    "maxGitBytes",
                    minimum=1,
                    maximum=16 * 1024 * 1024,
                ),
            ),
            peer=ControlConsolePeerConfiguration(
                max_openui_response_characters=_integer(
                    openui, "maxResponseCharacters", minimum=1
                ),
                max_openui_retries=_integer(openui, "maxRetries", minimum=0),
                max_prompt_characters=_integer(
                    pi_session, "maxPromptCharacters", minimum=1
                ),
                max_event_characters=_integer(
                    pi_session, "maxEventCharacters", minimum=1
                ),
                max_transcript_entries=_integer(
                    pi_session, "maxTranscriptEntries", minimum=1
                ),
                max_sessions=_integer(pi_session, "maxSessions", minimum=1),
            ),
        )

    @property
    def allowed_origins(self) -> frozenset[str]:
        """Return the only browser origins allowed to mutate the API."""
        host = self.server.host
        return frozenset(
            {
                f"http://{host}:{self.server.port}",
                f"http://{host}:{self.web.development_port}",
            }
        )


def _json_object(path: Path) -> JsonObject:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ControlConsoleConfigurationError(
            "control-console configuration is not valid JSON"
        ) from error
    if type(value) is not dict:
        raise ControlConsoleConfigurationError(
            "control-console configuration must be an object"
        )
    return cast(JsonObject, value)


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for name, value in pairs:
        if name in result:
            raise ControlConsoleConfigurationError(
                f"control-console configuration repeats field {name}"
            )
        result[name] = value
    return result


def _exact_fields(values: JsonObject, allowed: set[str], label: str) -> None:
    if set(values) != allowed:
        raise ControlConsoleConfigurationError(
            f"{label} fields do not match the reviewed configuration"
        )


def _mapping(values: JsonObject, name: str) -> JsonObject:
    value = values.get(name)
    if type(value) is not dict:
        raise ControlConsoleConfigurationError(f"{name} must be an object")
    return cast(JsonObject, value)


def _text(values: JsonObject, name: str) -> str:
    value = values.get(name)
    if type(value) is not str or not value:
        raise ControlConsoleConfigurationError(f"{name} must be nonempty text")
    return value


def _integer(
    values: JsonObject,
    name: str,
    *,
    minimum: int,
    maximum: int | None = None,
) -> int:
    value = values.get(name)
    if type(value) is not int or value < minimum:
        raise ControlConsoleConfigurationError(f"{name} is outside its bounds")
    if maximum is not None and value > maximum:
        raise ControlConsoleConfigurationError(f"{name} is outside its bounds")
    return value


def _optional_integer(
    values: JsonObject,
    name: str,
    *,
    default: int,
    minimum: int,
    maximum: int,
) -> int:
    if name not in values:
        return default
    return _integer(values, name, minimum=minimum, maximum=maximum)


def _optional_number(
    values: JsonObject,
    name: str,
    *,
    default: float,
    minimum: float,
    maximum: float,
) -> float:
    if name not in values:
        return default
    value = values[name]
    if type(value) not in (int, float):
        raise ControlConsoleConfigurationError(f"{name} is outside its bounds")
    result = float(cast(int | float, value))
    if not minimum <= result <= maximum:
        raise ControlConsoleConfigurationError(f"{name} is outside its bounds")
    return result


def _relative_path(value: str, label: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ControlConsoleConfigurationError(
            f"{label} must be a contained relative path"
        )
    return path


__all__ = [
    "ControlConsoleConfiguration",
    "ControlConsoleConfigurationError",
    "ControlConsolePeerConfiguration",
    "ControlConsoleRepositoryToolConfiguration",
    "ControlConsoleServerConfiguration",
    "ControlConsoleTaskConfiguration",
    "ControlConsoleWebConfiguration",
]
