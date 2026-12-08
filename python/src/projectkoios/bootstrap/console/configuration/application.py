"""Application, peer, and source configuration DataObject models."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal, cast

from projectkoios.base import DataObjectModel
from projectkoios.bootstrap.console.configuration.base import (
    PATH_PATTERN,
    ControlConsoleConfigurationError,
    bounded_integer,
    bounded_number,
    bounded_text,
    metadata,
    relative_path,
)
from projectkoios.bootstrap.console.configuration.repository_tools import (
    ControlConsolePeerRepositoryToolConfiguration,
    ControlConsoleRepositoryToolConfiguration,
)


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleWorkspaceConfiguration(DataObjectModel):
    """Represent the opaque configured workspace identity."""

    id: str = field(metadata=metadata({"minLength": 35, "maxLength": 35}))
    label: str = field(metadata=metadata({"minLength": 1, "maxLength": 128}))

    def __post_init__(self) -> None:
        if re.fullmatch(r"ws_[0-9a-f]{32}", self.id) is None:
            raise ControlConsoleConfigurationError("workspace id is invalid")
        bounded_text(self.label, name="workspace label", maximum=128)


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleServerConfiguration(DataObjectModel):
    """Hold the literal loopback HTTP and request bounds."""

    host: Literal["127.0.0.1"]
    port: int = field(metadata=metadata({"minimum": 1, "maximum": 65_535}))
    max_request_bytes: int = field(
        metadata=metadata({"minimum": 1, "maximum": 1024 * 1024})
    )
    request_timeout_seconds: float = field(
        metadata=metadata({"minimum": 0.1, "maximum": 300.0})
    )
    stream_timeout_seconds: float = field(
        metadata=metadata({"minimum": 1.0, "maximum": 3600.0})
    )

    def __post_init__(self) -> None:
        if self.host != "127.0.0.1":
            raise ControlConsoleConfigurationError(
                "control console must bind literal IPv4 loopback"
            )
        bounded_integer(self.port, name="port", minimum=1, maximum=65_535)
        bounded_integer(
            self.max_request_bytes,
            name="max_request_bytes",
            minimum=1,
            maximum=1024 * 1024,
        )
        bounded_number(
            self.request_timeout_seconds,
            name="request_timeout_seconds",
            minimum=0.1,
            maximum=300.0,
        )
        bounded_number(
            self.stream_timeout_seconds,
            name="stream_timeout_seconds",
            minimum=1.0,
            maximum=3600.0,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleWebSourceConfiguration(DataObjectModel):
    """Represent configured web paths before workspace resolution."""

    development_port: int = field(
        metadata=metadata({"minimum": 1, "maximum": 65_535})
    )
    build_directory: str = field(
        metadata=metadata(
            {"minLength": 1, "maxLength": 1_024, "pattern": PATH_PATTERN}
        )
    )

    def __post_init__(self) -> None:
        bounded_integer(
            self.development_port,
            name="development_port",
            minimum=1,
            maximum=65_535,
        )
        relative_path(self.build_directory, "web build directory")


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleWebConfiguration:
    """Hold resolved static-client and local-development configuration."""

    development_port: int
    build_directory: Path


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleTaskConfiguration(DataObjectModel):
    """Hold bounded Python task-catalog, edit, and review limits."""

    configuration_path: str = field(
        metadata=metadata(
            {"minLength": 1, "maxLength": 1_024, "pattern": PATH_PATTERN}
        )
    )
    max_document_bytes: int = field(metadata=metadata({"minimum": 1}))
    max_documents: int = field(metadata=metadata({"minimum": 1}))
    max_diff_bytes: int = field(metadata=metadata({"minimum": 1}))

    def __post_init__(self) -> None:
        relative_path(self.configuration_path, "document-family configuration")
        for name, value in (
            ("max_document_bytes", self.max_document_bytes),
            ("max_documents", self.max_documents),
            ("max_diff_bytes", self.max_diff_bytes),
        ):
            if type(value) is not int or value < 1:
                raise ControlConsoleConfigurationError(
                    f"{name} is outside its bounds"
                )


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleOpenUIConfiguration(DataObjectModel):
    max_response_characters: int = field(metadata=metadata({"minimum": 1}))
    max_retries: int = field(metadata=metadata({"minimum": 0}))

    def __post_init__(self) -> None:
        if (
            type(self.max_response_characters) is not int
            or self.max_response_characters < 1
        ):
            raise ControlConsoleConfigurationError(
                "max_response_characters is outside its bounds"
            )
        if type(self.max_retries) is not int or self.max_retries < 0:
            raise ControlConsoleConfigurationError(
                "max_retries is outside its bounds"
            )


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsolePiSessionConfiguration(DataObjectModel):
    max_prompt_characters: int = field(metadata=metadata({"minimum": 1}))
    max_event_characters: int = field(metadata=metadata({"minimum": 1}))
    max_transcript_entries: int = field(metadata=metadata({"minimum": 1}))
    max_sessions: int = field(metadata=metadata({"minimum": 1}))

    def __post_init__(self) -> None:
        for name, value in (
            ("max_prompt_characters", self.max_prompt_characters),
            ("max_event_characters", self.max_event_characters),
            ("max_transcript_entries", self.max_transcript_entries),
            ("max_sessions", self.max_sessions),
        ):
            if type(value) is not int or value < 1:
                raise ControlConsoleConfigurationError(
                    f"{name} is outside its bounds"
                )


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsolePeerConfiguration(DataObjectModel):
    """Compose Pi SDK peer configuration owned by Python."""

    openui: ControlConsoleOpenUIConfiguration
    pi_session: ControlConsolePiSessionConfiguration


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsolePeerTransportConfiguration(DataObjectModel):
    schema: Literal[
        "projectkoios.bootstrap.control-console-peer-configuration:1"
    ]
    openui: ControlConsoleOpenUIConfiguration
    pi_session: ControlConsolePiSessionConfiguration
    repository_tools: ControlConsolePeerRepositoryToolConfiguration
    tool_callback_timeout_milliseconds: int = field(
        metadata=metadata({"minimum": 1, "maximum": 600_000})
    )

    def to_mapping(self) -> dict[str, object]:
        return cast(
            dict[str, object],
            json.loads(json.dumps(asdict(self), allow_nan=False)),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleSourceConfiguration(DataObjectModel):
    """Represent the complete nested configuration document."""

    schema: Literal["projectkoios.bootstrap.control-console-configuration:1"]
    workspace: ControlConsoleWorkspaceConfiguration
    repository_root: str = field(
        metadata=metadata({"minLength": 1, "maxLength": 1_024})
    )
    server: ControlConsoleServerConfiguration
    web: ControlConsoleWebSourceConfiguration
    documents: ControlConsoleTaskConfiguration
    repository_tools: ControlConsoleRepositoryToolConfiguration
    peer: ControlConsolePeerConfiguration
