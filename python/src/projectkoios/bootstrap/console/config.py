"""Load and resolve model-first control-console configuration."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal, cast

import jsonschema  # type: ignore[import-untyped]
from projectkoios.bootstrap.console.configuration.application import (
    ControlConsoleOpenUIConfiguration,
    ControlConsolePeerConfiguration,
    ControlConsolePeerTransportConfiguration,
    ControlConsolePiSessionConfiguration,
    ControlConsoleServerConfiguration,
    ControlConsoleSourceConfiguration,
    ControlConsoleTaskConfiguration,
    ControlConsoleWebConfiguration,
    ControlConsoleWebSourceConfiguration,
    ControlConsoleWorkspaceConfiguration,
)
from projectkoios.bootstrap.console.configuration.base import (
    CONTROL_CONSOLE_CONFIGURATION_SCHEMA,
    CONTROL_CONSOLE_CONFIGURATION_SCHEMA_ID,
    CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA,
    CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA_ID,
    SUPPORTED_REPOSITORY_TOOL_NAMES,
    ControlConsoleConfigurationError,
    relative_path,
)
from projectkoios.bootstrap.console.configuration.repository_tools import (
    ControlConsolePeerRepositoryToolConfiguration,
    ControlConsoleRepositoryToolConfiguration,
    PiToolResultConfiguration,
    RepositoryContentConfiguration,
    RepositoryFilesystemConfiguration,
    RepositoryGitEvidenceConfiguration,
    RepositoryMutationConfiguration,
    RepositoryPathPolicyConfiguration,
    RepositoryToolApplicationConfiguration,
)
from projectkoios.bootstrap.console.configuration.schema import (
    control_console_configuration_schema,
    control_console_configuration_schema_bytes,
    control_console_peer_configuration_schema,
    control_console_peer_configuration_schema_bytes,
)
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext
from projectkoios.docs.validator import JsonObject


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleConfiguration:
    """Hold resolved FastAPI configuration and model-first child records."""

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
        source = source_path.resolve(strict=True)
        if not source.is_file() or not source.is_relative_to(
            workspace.worktree.root
        ):
            raise ControlConsoleConfigurationError(
                "control-console configuration must be a contained file"
            )
        values = _json_object(source)
        try:
            jsonschema.Draft202012Validator(
                control_console_configuration_schema()
            ).validate(values)
            configured = _source_configuration(values)
        except (jsonschema.ValidationError, TypeError, ValueError) as error:
            raise ControlConsoleConfigurationError(
                "control-console configuration is invalid"
            ) from error
        build_directory = (
            source.parent
            / relative_path(
                configured.web.build_directory,
                "web build directory",
            )
        ).resolve(strict=False)
        if not build_directory.is_relative_to(workspace.worktree.root):
            raise ControlConsoleConfigurationError(
                "web build directory escapes the worktree"
            )
        configuration_relative = source.relative_to(workspace.worktree.root)
        protected_paths = tuple(
            dict.fromkeys(
                (
                    *configured.repository_tools.path_policy.protected_paths,
                    configuration_relative.as_posix(),
                )
            )
        )
        repository_tools = replace(
            configured.repository_tools,
            path_policy=replace(
                configured.repository_tools.path_policy,
                protected_paths=protected_paths,
            ),
        )
        return cls(
            source_path=source,
            server=configured.server,
            web=ControlConsoleWebConfiguration(
                development_port=configured.web.development_port,
                build_directory=build_directory,
            ),
            tasks=configured.documents,
            repository_tools=repository_tools,
            peer=configured.peer,
        )

    def peer_transport_configuration(
        self,
    ) -> ControlConsolePeerTransportConfiguration:
        return ControlConsolePeerTransportConfiguration(
            schema=CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA,
            openui=self.peer.openui,
            pi_session=self.peer.pi_session,
            repository_tools=self.repository_tools.peer_configuration(),
            tool_callback_timeout_milliseconds=round(
                self.server.request_timeout_seconds * 1_000
            ),
        )

    @property
    def allowed_origins(self) -> frozenset[str]:
        host = self.server.host
        return frozenset(
            {
                f"http://{host}:{self.server.port}",
                f"http://{host}:{self.web.development_port}",
            }
        )


def _json_object(path: Path) -> JsonObject:
    def reject_constant(_value: str) -> object:
        raise ControlConsoleConfigurationError(
            "control-console configuration contains a nonstandard number"
        )

    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=reject_constant,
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


def _source_configuration(
    values: JsonObject,
) -> ControlConsoleSourceConfiguration:
    workspace = cast(JsonObject, values["workspace"])
    server = cast(JsonObject, values["server"])
    web = cast(JsonObject, values["web"])
    documents = cast(JsonObject, values["documents"])
    tools = cast(JsonObject, values["repository_tools"])
    application = cast(JsonObject, tools["application"])
    path_policy = cast(JsonObject, tools["path_policy"])
    filesystem = cast(JsonObject, tools["filesystem"])
    content = cast(JsonObject, tools["content"])
    mutation = cast(JsonObject, tools["mutation"])
    git_evidence = cast(JsonObject, tools["git_evidence"])
    results = cast(JsonObject, tools["results"])
    peer = cast(JsonObject, values["peer"])
    openui = cast(JsonObject, peer["openui"])
    pi_session = cast(JsonObject, peer["pi_session"])
    return ControlConsoleSourceConfiguration(
        schema=cast(
            Literal["projectkoios.bootstrap.control-console-configuration:1"],
            values["schema"],
        ),
        workspace=ControlConsoleWorkspaceConfiguration(
            id=cast(str, workspace["id"]),
            label=cast(str, workspace["label"]),
        ),
        repository_root=cast(str, values["repository_root"]),
        server=ControlConsoleServerConfiguration(
            host=cast(Literal["127.0.0.1"], server["host"]),
            port=cast(int, server["port"]),
            max_request_bytes=cast(int, server["max_request_bytes"]),
            request_timeout_seconds=float(
                cast(int | float, server["request_timeout_seconds"])
            ),
            stream_timeout_seconds=float(
                cast(int | float, server["stream_timeout_seconds"])
            ),
        ),
        web=ControlConsoleWebSourceConfiguration(
            development_port=cast(int, web["development_port"]),
            build_directory=cast(str, web["build_directory"]),
        ),
        documents=ControlConsoleTaskConfiguration(
            configuration_path=cast(str, documents["configuration_path"]),
            max_document_bytes=cast(int, documents["max_document_bytes"]),
            max_documents=cast(int, documents["max_documents"]),
            max_diff_bytes=cast(int, documents["max_diff_bytes"]),
        ),
        repository_tools=ControlConsoleRepositoryToolConfiguration(
            application=RepositoryToolApplicationConfiguration(
                enabled_names=tuple(
                    cast(list[str], application["enabled_names"])
                ),
                max_tool_call_id_characters=cast(
                    int, application["max_tool_call_id_characters"]
                ),
            ),
            path_policy=RepositoryPathPolicyConfiguration(
                max_path_characters=cast(
                    int, path_policy["max_path_characters"]
                ),
                sensitive_names=tuple(
                    cast(list[str], path_policy["sensitive_names"])
                ),
                sensitive_name_prefixes=tuple(
                    cast(list[str], path_policy["sensitive_name_prefixes"])
                ),
                sensitive_suffixes=tuple(
                    cast(list[str], path_policy["sensitive_suffixes"])
                ),
                protected_basenames=tuple(
                    cast(list[str], path_policy["protected_basenames"])
                ),
                protected_prefixes=tuple(
                    cast(list[str], path_policy["protected_prefixes"])
                ),
                protected_paths=tuple(
                    cast(list[str], path_policy["protected_paths"])
                ),
            ),
            filesystem=RepositoryFilesystemConfiguration(
                max_file_bytes=cast(int, filesystem["max_file_bytes"]),
                temporary_file_attempts=cast(
                    int, filesystem["temporary_file_attempts"]
                ),
                skip_directories=tuple(
                    cast(list[str], filesystem["skip_directories"])
                ),
            ),
            content=RepositoryContentConfiguration(
                max_search_files=cast(int, content["max_search_files"]),
                max_search_results=cast(int, content["max_search_results"]),
                default_search_results=cast(
                    int, content["default_search_results"]
                ),
                max_query_characters=cast(int, content["max_query_characters"]),
                max_search_line_characters=cast(
                    int, content["max_search_line_characters"]
                ),
                search_context_characters=cast(
                    int, content["search_context_characters"]
                ),
                max_read_lines=cast(int, content["max_read_lines"]),
                default_read_lines=cast(int, content["default_read_lines"]),
            ),
            mutation=RepositoryMutationConfiguration(
                max_write_bytes=cast(int, mutation["max_write_bytes"])
            ),
            git_evidence=RepositoryGitEvidenceConfiguration(
                max_stdout_bytes=cast(int, git_evidence["max_stdout_bytes"]),
                max_stderr_bytes=cast(int, git_evidence["max_stderr_bytes"]),
                max_status_entries=cast(
                    int, git_evidence["max_status_entries"]
                ),
                max_diff_paths=cast(int, git_evidence["max_diff_paths"]),
                timeout_seconds=cast(int, git_evidence["timeout_seconds"]),
            ),
            results=PiToolResultConfiguration(
                max_characters=cast(int, results["max_characters"])
            ),
        ),
        peer=ControlConsolePeerConfiguration(
            openui=ControlConsoleOpenUIConfiguration(
                max_response_characters=cast(
                    int, openui["max_response_characters"]
                ),
                max_retries=cast(int, openui["max_retries"]),
            ),
            pi_session=ControlConsolePiSessionConfiguration(
                max_prompt_characters=cast(
                    int, pi_session["max_prompt_characters"]
                ),
                max_event_characters=cast(
                    int, pi_session["max_event_characters"]
                ),
                max_transcript_entries=cast(
                    int, pi_session["max_transcript_entries"]
                ),
                max_sessions=cast(int, pi_session["max_sessions"]),
            ),
        ),
    )


__all__ = [
    "CONTROL_CONSOLE_CONFIGURATION_SCHEMA",
    "CONTROL_CONSOLE_CONFIGURATION_SCHEMA_ID",
    "CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA",
    "CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA_ID",
    "SUPPORTED_REPOSITORY_TOOL_NAMES",
    "ControlConsoleConfiguration",
    "ControlConsoleConfigurationError",
    "ControlConsoleOpenUIConfiguration",
    "ControlConsolePeerConfiguration",
    "ControlConsolePeerRepositoryToolConfiguration",
    "ControlConsolePeerTransportConfiguration",
    "ControlConsolePiSessionConfiguration",
    "ControlConsoleRepositoryToolConfiguration",
    "ControlConsoleServerConfiguration",
    "ControlConsoleSourceConfiguration",
    "ControlConsoleTaskConfiguration",
    "ControlConsoleWebConfiguration",
    "ControlConsoleWebSourceConfiguration",
    "PiToolResultConfiguration",
    "RepositoryContentConfiguration",
    "RepositoryFilesystemConfiguration",
    "RepositoryGitEvidenceConfiguration",
    "RepositoryMutationConfiguration",
    "RepositoryPathPolicyConfiguration",
    "RepositoryToolApplicationConfiguration",
    "control_console_configuration_schema",
    "control_console_configuration_schema_bytes",
    "control_console_peer_configuration_schema",
    "control_console_peer_configuration_schema_bytes",
]
