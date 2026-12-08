"""Nested repository-tool configuration DataObject models."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from projectkoios.base import DataObjectModel
from projectkoios.bootstrap.console.configuration.base import (
    PATH_NAME_PATTERN,
    PATH_PATTERN,
    SUFFIX_PATTERN,
    SUPPORTED_REPOSITORY_TOOL_NAME_SET,
    SUPPORTED_REPOSITORY_TOOL_NAMES,
    TOOL_NAME_PATTERN,
    ControlConsoleConfigurationError,
    bounded_integer,
    bounded_text_tuple,
    metadata,
    relative_path,
)


@dataclass(frozen=True, slots=True, kw_only=True)
class RepositoryToolApplicationConfiguration(DataObjectModel):
    """Hold enabled callback names and invocation identifier bounds."""

    enabled_names: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 16, "uniqueItems": True},
            item_constraints={
                "pattern": TOOL_NAME_PATTERN,
                "enum": list(SUPPORTED_REPOSITORY_TOOL_NAMES),
            },
        )
    )
    max_tool_call_id_characters: int = field(
        metadata=metadata({"minimum": 1, "maximum": 4_096})
    )

    def __post_init__(self) -> None:
        names = bounded_text_tuple(
            self.enabled_names,
            name="enabled_names",
            pattern=re.compile(TOOL_NAME_PATTERN),
        )
        if any(
            name not in SUPPORTED_REPOSITORY_TOOL_NAME_SET for name in names
        ):
            raise ControlConsoleConfigurationError(
                "enabled_names contains an unsupported repository tool"
            )
        bounded_integer(
            self.max_tool_call_id_characters,
            name="max_tool_call_id_characters",
            minimum=1,
            maximum=4_096,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class RepositoryPathPolicyConfiguration(DataObjectModel):
    """Hold repository-relative path and protected-record policy."""

    max_path_characters: int = field(
        metadata=metadata({"minimum": 1, "maximum": 4_096})
    )
    sensitive_names: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 1_000, "uniqueItems": True},
            item_constraints={"pattern": PATH_NAME_PATTERN},
        )
    )
    sensitive_name_prefixes: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 1_000, "uniqueItems": True},
            item_constraints={"pattern": PATH_NAME_PATTERN},
        )
    )
    sensitive_suffixes: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 1_000, "uniqueItems": True},
            item_constraints={"pattern": SUFFIX_PATTERN},
        )
    )
    protected_basenames: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 1_000, "uniqueItems": True},
            item_constraints={"pattern": PATH_NAME_PATTERN},
        )
    )
    protected_prefixes: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 1_000, "uniqueItems": True},
            item_constraints={"pattern": PATH_PATTERN},
        )
    )
    protected_paths: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 1_000, "uniqueItems": True},
            item_constraints={"pattern": PATH_PATTERN},
        )
    )

    def __post_init__(self) -> None:
        bounded_integer(
            self.max_path_characters,
            name="max_path_characters",
            minimum=1,
            maximum=4_096,
        )
        for name, values, pattern in (
            ("sensitive_names", self.sensitive_names, PATH_NAME_PATTERN),
            (
                "sensitive_name_prefixes",
                self.sensitive_name_prefixes,
                PATH_NAME_PATTERN,
            ),
            ("sensitive_suffixes", self.sensitive_suffixes, SUFFIX_PATTERN),
            (
                "protected_basenames",
                self.protected_basenames,
                PATH_NAME_PATTERN,
            ),
        ):
            bounded_text_tuple(
                values,
                name=name,
                pattern=re.compile(pattern),
            )
        for name, values in (
            ("protected_prefixes", self.protected_prefixes),
            ("protected_paths", self.protected_paths),
        ):
            bounded_text_tuple(values, name=name)
            for value in values:
                relative_path(value, name)

    @property
    def protected_prefix_parts(self) -> tuple[tuple[str, ...], ...]:
        return tuple(
            tuple(part.lower() for part in Path(value).parts)
            for value in self.protected_prefixes
        )

    @property
    def protected_path_parts(self) -> tuple[tuple[str, ...], ...]:
        return tuple(
            tuple(part.lower() for part in Path(value).parts)
            for value in self.protected_paths
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class RepositoryFilesystemConfiguration(DataObjectModel):
    """Hold bounded descriptor-relative filesystem behavior."""

    max_file_bytes: int = field(
        metadata=metadata({"minimum": 1, "maximum": 16 * 1024 * 1024})
    )
    temporary_file_attempts: int = field(
        metadata=metadata({"minimum": 1, "maximum": 10_000})
    )
    skip_directories: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 1_000, "uniqueItems": True},
            item_constraints={"pattern": PATH_NAME_PATTERN},
        )
    )

    def __post_init__(self) -> None:
        bounded_integer(
            self.max_file_bytes,
            name="max_file_bytes",
            minimum=1,
            maximum=16 * 1024 * 1024,
        )
        bounded_integer(
            self.temporary_file_attempts,
            name="temporary_file_attempts",
            minimum=1,
            maximum=10_000,
        )
        bounded_text_tuple(
            self.skip_directories,
            name="skip_directories",
            pattern=re.compile(PATH_NAME_PATTERN),
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class RepositoryContentConfiguration(DataObjectModel):
    """Hold bounded file reading and literal-search behavior."""

    max_search_files: int = field(
        metadata=metadata({"minimum": 1, "maximum": 100_000})
    )
    max_search_results: int = field(
        metadata=metadata({"minimum": 1, "maximum": 10_000})
    )
    default_search_results: int = field(metadata=metadata({"minimum": 1}))
    max_query_characters: int = field(
        metadata=metadata({"minimum": 1, "maximum": 100_000})
    )
    max_search_line_characters: int = field(
        metadata=metadata({"minimum": 1, "maximum": 100_000})
    )
    search_context_characters: int = field(metadata=metadata({"minimum": 0}))
    max_read_lines: int = field(
        metadata=metadata({"minimum": 1, "maximum": 100_000})
    )
    default_read_lines: int = field(metadata=metadata({"minimum": 1}))

    def __post_init__(self) -> None:
        for name, value, minimum, maximum in (
            ("max_search_files", self.max_search_files, 1, 100_000),
            ("max_search_results", self.max_search_results, 1, 10_000),
            ("max_query_characters", self.max_query_characters, 1, 100_000),
            (
                "max_search_line_characters",
                self.max_search_line_characters,
                1,
                100_000,
            ),
            ("max_read_lines", self.max_read_lines, 1, 100_000),
        ):
            bounded_integer(value, name=name, minimum=minimum, maximum=maximum)
        bounded_integer(
            self.default_search_results,
            name="default_search_results",
            minimum=1,
            maximum=self.max_search_results,
        )
        bounded_integer(
            self.search_context_characters,
            name="search_context_characters",
            minimum=0,
            maximum=self.max_search_line_characters,
        )
        bounded_integer(
            self.default_read_lines,
            name="default_read_lines",
            minimum=1,
            maximum=self.max_read_lines,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class RepositoryMutationConfiguration(DataObjectModel):
    """Hold bounded repository mutation behavior."""

    max_write_bytes: int = field(
        metadata=metadata({"minimum": 1, "maximum": 16 * 1024 * 1024})
    )

    def __post_init__(self) -> None:
        bounded_integer(
            self.max_write_bytes,
            name="max_write_bytes",
            minimum=1,
            maximum=16 * 1024 * 1024,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class RepositoryGitEvidenceConfiguration(DataObjectModel):
    """Hold bounded read-only Git evidence behavior."""

    max_stdout_bytes: int = field(
        metadata=metadata({"minimum": 1, "maximum": 16 * 1024 * 1024})
    )
    max_stderr_bytes: int = field(
        metadata=metadata({"minimum": 1, "maximum": 1024 * 1024})
    )
    max_status_entries: int = field(
        metadata=metadata({"minimum": 1, "maximum": 100_000})
    )
    max_diff_paths: int = field(
        metadata=metadata({"minimum": 1, "maximum": 1_000})
    )
    timeout_seconds: int = field(
        metadata=metadata({"minimum": 1, "maximum": 300})
    )

    def __post_init__(self) -> None:
        for name, value, maximum in (
            ("max_stdout_bytes", self.max_stdout_bytes, 16 * 1024 * 1024),
            ("max_stderr_bytes", self.max_stderr_bytes, 1024 * 1024),
            ("max_status_entries", self.max_status_entries, 100_000),
            ("max_diff_paths", self.max_diff_paths, 1_000),
            ("timeout_seconds", self.timeout_seconds, 300),
        ):
            bounded_integer(value, name=name, minimum=1, maximum=maximum)


@dataclass(frozen=True, slots=True, kw_only=True)
class PiToolResultConfiguration(DataObjectModel):
    """Hold the maximum serialized Pi callback result size."""

    max_characters: int = field(
        metadata=metadata({"minimum": 1, "maximum": 1024 * 1024})
    )

    def __post_init__(self) -> None:
        bounded_integer(
            self.max_characters,
            name="max_characters",
            minimum=1,
            maximum=1024 * 1024,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleRepositoryToolConfiguration(DataObjectModel):
    """Compose the exact configuration owned by repository-tool components."""

    application: RepositoryToolApplicationConfiguration
    path_policy: RepositoryPathPolicyConfiguration
    filesystem: RepositoryFilesystemConfiguration
    content: RepositoryContentConfiguration
    mutation: RepositoryMutationConfiguration
    git_evidence: RepositoryGitEvidenceConfiguration
    results: PiToolResultConfiguration

    def __post_init__(self) -> None:
        expected = (
            (self.application, RepositoryToolApplicationConfiguration),
            (self.path_policy, RepositoryPathPolicyConfiguration),
            (self.filesystem, RepositoryFilesystemConfiguration),
            (self.content, RepositoryContentConfiguration),
            (self.mutation, RepositoryMutationConfiguration),
            (self.git_evidence, RepositoryGitEvidenceConfiguration),
            (self.results, PiToolResultConfiguration),
        )
        if any(not isinstance(value, kind) for value, kind in expected):
            raise TypeError("repository tool configurations are invalid")

    def peer_configuration(
        self,
    ) -> ControlConsolePeerRepositoryToolConfiguration:
        return ControlConsolePeerRepositoryToolConfiguration(
            enabled_names=self.application.enabled_names,
            max_path_characters=self.path_policy.max_path_characters,
            max_query_characters=self.content.max_query_characters,
            max_search_results=self.content.max_search_results,
            max_read_lines=self.content.max_read_lines,
            max_git_diff_paths=self.git_evidence.max_diff_paths,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsolePeerRepositoryToolConfiguration(DataObjectModel):
    enabled_names: tuple[str, ...] = field(
        metadata=metadata(
            {"maxItems": 16, "uniqueItems": True},
            item_constraints={
                "pattern": TOOL_NAME_PATTERN,
                "enum": list(SUPPORTED_REPOSITORY_TOOL_NAMES),
            },
        )
    )
    max_path_characters: int = field(
        metadata=metadata({"minimum": 1, "maximum": 4_096})
    )
    max_query_characters: int = field(
        metadata=metadata({"minimum": 1, "maximum": 100_000})
    )
    max_search_results: int = field(
        metadata=metadata({"minimum": 1, "maximum": 10_000})
    )
    max_read_lines: int = field(
        metadata=metadata({"minimum": 1, "maximum": 100_000})
    )
    max_git_diff_paths: int = field(
        metadata=metadata({"minimum": 1, "maximum": 1_000})
    )

    def __post_init__(self) -> None:
        names = bounded_text_tuple(
            self.enabled_names,
            name="enabled_names",
            pattern=re.compile(TOOL_NAME_PATTERN),
        )
        if any(
            name not in SUPPORTED_REPOSITORY_TOOL_NAME_SET for name in names
        ):
            raise ControlConsoleConfigurationError(
                "enabled_names contains an unsupported repository tool"
            )
        for name, value, maximum in (
            ("max_path_characters", self.max_path_characters, 4_096),
            ("max_query_characters", self.max_query_characters, 100_000),
            ("max_search_results", self.max_search_results, 10_000),
            ("max_read_lines", self.max_read_lines, 100_000),
            ("max_git_diff_paths", self.max_git_diff_paths, 1_000),
        ):
            bounded_integer(value, name=name, minimum=1, maximum=maximum)
