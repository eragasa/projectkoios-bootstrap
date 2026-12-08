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
    """Hold per-repository tool policy, containment, and output limits."""

    enabled_names: tuple[str, ...]
    max_path_characters: int
    max_tool_call_id_characters: int
    max_file_bytes: int
    max_write_bytes: int
    max_result_characters: int
    max_search_files: int
    max_search_results: int
    default_search_results: int
    max_query_characters: int
    max_search_line_characters: int
    search_context_characters: int
    max_read_lines: int
    default_read_lines: int
    max_git_bytes: int
    max_git_stderr_bytes: int
    max_git_status_entries: int
    max_git_diff_paths: int
    git_timeout_seconds: int
    temporary_file_attempts: int
    skip_directories: tuple[str, ...]
    sensitive_names: tuple[str, ...]
    sensitive_name_prefixes: tuple[str, ...]
    sensitive_suffixes: tuple[str, ...]
    protected_basenames: tuple[str, ...]
    protected_prefixes: tuple[tuple[str, ...], ...]
    protected_paths: tuple[tuple[str, ...], ...]

    def peer_mapping(self) -> dict[str, int]:
        """Return model-input bounds required by strict proxy schemas."""
        return {
            "maxPathCharacters": self.max_path_characters,
            "maxQueryCharacters": self.max_query_characters,
            "maxSearchResults": self.max_search_results,
            "maxReadLines": self.max_read_lines,
            "maxGitDiffPaths": self.max_git_diff_paths,
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsolePeerConfiguration:
    """Hold bounded Pi SDK peer limits transferred by Python."""

    max_openui_response_characters: int
    max_openui_retries: int
    max_prompt_characters: int
    max_event_characters: int
    max_transcript_entries: int
    max_sessions: int

    def to_mapping(
        self,
        *,
        repository_tools: ControlConsoleRepositoryToolConfiguration,
    ) -> dict[str, object]:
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
            "repositoryTools": repository_tools.peer_mapping(),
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
                "enabledNames",
                "maxPathCharacters",
                "maxToolCallIdCharacters",
                "maxFileBytes",
                "maxWriteBytes",
                "maxResultCharacters",
                "maxSearchFiles",
                "maxSearchResults",
                "defaultSearchResults",
                "maxQueryCharacters",
                "maxSearchLineCharacters",
                "searchContextCharacters",
                "maxReadLines",
                "defaultReadLines",
                "maxGitBytes",
                "maxGitStderrBytes",
                "maxGitStatusEntries",
                "maxGitDiffPaths",
                "gitTimeoutSeconds",
                "temporaryFileAttempts",
                "skipDirectories",
                "sensitiveNames",
                "sensitiveNamePrefixes",
                "sensitiveSuffixes",
                "protectedBasenames",
                "protectedPrefixes",
                "protectedPaths",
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
                enabled_names=_text_tuple(
                    repository_tools, "enabledNames", allow_empty=True
                ),
                max_path_characters=_integer(
                    repository_tools,
                    "maxPathCharacters",
                    minimum=1,
                    maximum=4_096,
                ),
                max_tool_call_id_characters=_integer(
                    repository_tools,
                    "maxToolCallIdCharacters",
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
                default_search_results=_bounded_integer(
                    repository_tools,
                    "defaultSearchResults",
                    maximum_name="maxSearchResults",
                ),
                max_query_characters=_integer(
                    repository_tools,
                    "maxQueryCharacters",
                    minimum=1,
                    maximum=100_000,
                ),
                max_search_line_characters=_integer(
                    repository_tools,
                    "maxSearchLineCharacters",
                    minimum=1,
                    maximum=100_000,
                ),
                search_context_characters=_bounded_integer(
                    repository_tools,
                    "searchContextCharacters",
                    maximum_name="maxSearchLineCharacters",
                    minimum=0,
                ),
                max_read_lines=_integer(
                    repository_tools,
                    "maxReadLines",
                    minimum=1,
                    maximum=100_000,
                ),
                default_read_lines=_bounded_integer(
                    repository_tools,
                    "defaultReadLines",
                    maximum_name="maxReadLines",
                ),
                max_git_bytes=_integer(
                    repository_tools,
                    "maxGitBytes",
                    minimum=1,
                    maximum=16 * 1024 * 1024,
                ),
                max_git_stderr_bytes=_integer(
                    repository_tools,
                    "maxGitStderrBytes",
                    minimum=1,
                    maximum=1024 * 1024,
                ),
                max_git_status_entries=_integer(
                    repository_tools,
                    "maxGitStatusEntries",
                    minimum=1,
                    maximum=100_000,
                ),
                max_git_diff_paths=_integer(
                    repository_tools,
                    "maxGitDiffPaths",
                    minimum=1,
                    maximum=1_000,
                ),
                git_timeout_seconds=_integer(
                    repository_tools,
                    "gitTimeoutSeconds",
                    minimum=1,
                    maximum=300,
                ),
                temporary_file_attempts=_integer(
                    repository_tools,
                    "temporaryFileAttempts",
                    minimum=1,
                    maximum=10_000,
                ),
                skip_directories=_path_name_tuple(
                    repository_tools, "skipDirectories"
                ),
                sensitive_names=_path_name_tuple(
                    repository_tools, "sensitiveNames"
                ),
                sensitive_name_prefixes=_path_name_tuple(
                    repository_tools, "sensitiveNamePrefixes"
                ),
                sensitive_suffixes=_suffix_tuple(
                    repository_tools, "sensitiveSuffixes"
                ),
                protected_basenames=_path_name_tuple(
                    repository_tools, "protectedBasenames"
                ),
                protected_prefixes=_relative_parts_tuple(
                    repository_tools, "protectedPrefixes"
                ),
                protected_paths=_protected_paths(
                    source=source,
                    workspace=workspace,
                    configured=_relative_parts_tuple(
                        repository_tools, "protectedPaths"
                    ),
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


def _bounded_integer(
    values: JsonObject,
    name: str,
    *,
    maximum_name: str,
    minimum: int = 1,
) -> int:
    return _integer(
        values,
        name,
        minimum=minimum,
        maximum=_integer(values, maximum_name, minimum=1),
    )


def _text_tuple(
    values: JsonObject,
    name: str,
    *,
    lower: bool = False,
    allow_empty: bool = False,
) -> tuple[str, ...]:
    value = values.get(name)
    if (
        type(value) is not list
        or (not value and not allow_empty)
        or len(value) > 1_000
    ):
        raise ControlConsoleConfigurationError(f"{name} must be bounded text")
    result: list[str] = []
    for item in value:
        if (
            type(item) is not str
            or not item
            or item != item.strip()
            or len(item) > 1_024
            or any(ord(character) < 32 for character in item)
        ):
            raise ControlConsoleConfigurationError(
                f"{name} must contain bounded text"
            )
        normalized = item.lower() if lower else item
        if normalized in result:
            raise ControlConsoleConfigurationError(
                f"{name} must not contain duplicates"
            )
        result.append(normalized)
    return tuple(result)


def _path_name_tuple(values: JsonObject, name: str) -> tuple[str, ...]:
    result = _text_tuple(values, name, lower=True, allow_empty=True)
    if any(
        value in {".", ".."} or "/" in value or "\\" in value
        for value in result
    ):
        raise ControlConsoleConfigurationError(
            f"{name} must contain repository path names"
        )
    return result


def _suffix_tuple(values: JsonObject, name: str) -> tuple[str, ...]:
    result = _path_name_tuple(values, name)
    if any(not value.startswith(".") for value in result):
        raise ControlConsoleConfigurationError(f"{name} must contain suffixes")
    return result


def _relative_parts_tuple(
    values: JsonObject,
    name: str,
) -> tuple[tuple[str, ...], ...]:
    result: list[tuple[str, ...]] = []
    for value in _text_tuple(values, name, allow_empty=True):
        parts = tuple(
            part.lower() for part in _relative_path(value, name).parts
        )
        if not parts:
            raise ControlConsoleConfigurationError(
                f"{name} must contain relative paths"
            )
        result.append(parts)
    return tuple(result)


def _protected_paths(
    *,
    source: Path,
    workspace: RepositoryWorkspaceContext,
    configured: tuple[tuple[str, ...], ...],
) -> tuple[tuple[str, ...], ...]:
    configuration = tuple(
        part.lower()
        for part in source.relative_to(workspace.worktree.root).parts
    )
    return tuple(dict.fromkeys((*configured, configuration)))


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
