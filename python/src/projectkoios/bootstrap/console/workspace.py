"""Resolve one server-owned repository workspace for the control console."""

from __future__ import annotations

import json
import os
import re
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, cast

from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)
from projectkoios.docs.configuration import (
    DocumentFamilyConfiguration,
    DocumentFamilyName,
)
from projectkoios.docs.validator import JsonDocumentValidator, JsonObject

WORKSPACE_PUBLIC_SCHEMA: Final = "projectkoios.control.workspace:1"
_WORKSPACE_ID = re.compile(r"^ws_[0-9a-f]{32}$", re.ASCII)
_CONFIGURATION_SCHEMA = Path(
    "specs/json/document-families/schema/v0/schema.json"
)


class RepositoryWorkspaceError(ValueError):
    """Report invalid or unavailable repository-workspace configuration."""


@dataclass(frozen=True, slots=True, kw_only=True)
class WorkspaceIdentity:
    """Identify one configured workspace without exposing its server paths."""

    workspace_id: str
    label: str

    def __post_init__(self) -> None:
        """Validate the bounded opaque identifier and display label."""
        if type(self.workspace_id) is not str or not _WORKSPACE_ID.fullmatch(
            self.workspace_id
        ):
            raise RepositoryWorkspaceError(
                "workspace id must be an opaque ws_ identifier"
            )
        if (
            type(self.label) is not str
            or not self.label
            or self.label != self.label.strip()
            or len(self.label) > 128
            or any(
                ord(character) < 32 or ord(character) == 127
                for character in self.label
            )
        ):
            raise RepositoryWorkspaceError(
                "workspace label must be bounded display text"
            )

    def public_mapping(self) -> dict[str, str]:
        """Return the complete path-free browser identity projection."""
        return {
            "schema": WORKSPACE_PUBLIC_SCHEMA,
            "id": self.workspace_id,
            "label": self.label,
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class RepositoryWorkspaceContext:
    """Hold the immutable server-side scope for one repository workspace."""

    identity: WorkspaceIdentity
    worktree: GitRepositoryWorktree
    task_configuration_path: Path
    task_source_root: Path
    task_output_root: Path
    task_schema_path: Path
    pi_agent_root: Path
    pi_session_root: Path
    pi_session_directory: Path
    shared_space_root: Path

    def __post_init__(self) -> None:
        """Reject inconsistent, noncanonical, or escaping scope values."""
        if not isinstance(self.identity, WorkspaceIdentity):
            raise TypeError("identity must be a WorkspaceIdentity")
        if not isinstance(self.worktree, GitRepositoryWorktree):
            raise TypeError("worktree must be a GitRepositoryWorktree")
        root = self.worktree.root
        for name, value in (
            ("task_configuration_path", self.task_configuration_path),
            ("task_source_root", self.task_source_root),
            ("task_output_root", self.task_output_root),
            ("task_schema_path", self.task_schema_path),
            ("pi_agent_root", self.pi_agent_root),
            ("pi_session_root", self.pi_session_root),
            ("pi_session_directory", self.pi_session_directory),
            ("shared_space_root", self.shared_space_root),
        ):
            if not isinstance(value, Path):
                raise TypeError(f"{name} must be a pathlib Path")
            if not value.is_absolute():
                raise RepositoryWorkspaceError(f"{name} must be absolute")
            if value.resolve(strict=False) != value:
                raise RepositoryWorkspaceError(f"{name} must be canonical")
        for name, value in (
            ("task_configuration_path", self.task_configuration_path),
            ("task_source_root", self.task_source_root),
            ("task_output_root", self.task_output_root),
            ("task_schema_path", self.task_schema_path),
            ("shared_space_root", self.shared_space_root),
        ):
            if not value.is_relative_to(root):
                raise RepositoryWorkspaceError(
                    f"{name} must remain inside the configured worktree"
                )
        if not self.task_configuration_path.is_file():
            raise RepositoryWorkspaceError(
                "task_configuration_path must be a regular file"
            )
        if not self.task_schema_path.is_file():
            raise RepositoryWorkspaceError(
                "task_schema_path must be a regular file"
            )
        for name, value in (
            ("task_source_root", self.task_source_root),
            ("task_output_root", self.task_output_root),
            ("shared_space_root", self.shared_space_root),
        ):
            if not value.is_dir():
                raise RepositoryWorkspaceError(f"{name} must be a directory")
        for name, value in (
            ("pi_agent_root", self.pi_agent_root),
            ("pi_session_root", self.pi_session_root),
            ("pi_session_directory", self.pi_session_directory),
        ):
            if value.exists() and not value.is_dir():
                raise RepositoryWorkspaceError(f"{name} must be a directory")
        expected_sessions = (self.pi_agent_root / "sessions").resolve(
            strict=False
        )
        if self.pi_session_root != expected_sessions:
            raise RepositoryWorkspaceError(
                "pi_session_root must be the Pi agent sessions directory"
            )
        expected_session_directory = _pi_default_session_directory(
            root, self.pi_agent_root
        ).resolve(strict=False)
        if self.pi_session_directory != expected_session_directory:
            raise RepositoryWorkspaceError(
                "pi_session_directory must be Pi's native worktree directory"
            )
        if not self.pi_session_directory.is_relative_to(self.pi_session_root):
            raise RepositoryWorkspaceError(
                "pi_session_directory must remain inside the Pi session root"
            )
        if self.shared_space_root != root:
            raise RepositoryWorkspaceError(
                "the initial shared-space root must be the configured worktree"
            )

    @property
    def git_scope_root(self) -> Path:
        """Return the only Git worktree root granted to application services."""
        return self.worktree.root

    def public_mapping(self) -> dict[str, str]:
        """Project only the opaque identity to browser transport."""
        return self.identity.public_mapping()

    def pi_peer_mapping(self) -> dict[str, str]:
        """Project only the private scope required by the Pi SDK peer."""
        return {
            "schema": "projectkoios.bootstrap.pi-peer-workspace:1",
            "cwd": str(self.worktree.root),
            "piAgentDirectory": str(self.pi_agent_root),
            "piSessionDirectory": str(self.pi_session_directory),
        }

    def validated_mapping(self) -> dict[str, object]:
        """Return the exact private scope transferred to the Python server."""
        return {
            "schema": "projectkoios.bootstrap.validated-workspace:1",
            "identity": self.public_mapping(),
            "repositoryRoot": str(self.worktree.root),
            "taskConfigurationPath": str(self.task_configuration_path),
            "taskSourceRoot": str(self.task_source_root),
            "taskOutputRoot": str(self.task_output_root),
            "taskSchemaPath": str(self.task_schema_path),
            "piAgentDirectory": str(self.pi_agent_root),
            "piSessionRoot": str(self.pi_session_root),
            "piSessionDirectory": str(self.pi_session_directory),
            "sharedSpaceRoot": str(self.shared_space_root),
        }


class RepositoryWorkspaceResolver(ABC):
    """Resolve the workspace selected by server-side application composition."""

    @abstractmethod
    def resolve(self) -> RepositoryWorkspaceContext:
        """Return one resolved repository workspace."""


class SingleRepositoryWorkspaceResolver(RepositoryWorkspaceResolver):
    """Always return the one configured repository workspace."""

    __slots__ = ("_workspace",)

    def __init__(self, workspace: RepositoryWorkspaceContext) -> None:
        if not isinstance(workspace, RepositoryWorkspaceContext):
            raise TypeError("workspace must be a RepositoryWorkspaceContext")
        self._workspace = workspace

    def resolve(self) -> RepositoryWorkspaceContext:
        """Return the exact configured context without caller selection."""
        return self._workspace


class RepositoryWorkspaceConfiguration:
    """Build a repository workspace from reviewed server configuration."""

    __slots__ = ()

    @classmethod
    def load(
        cls,
        *,
        config_path: Path,
        environ: Mapping[str, str] | None = None,
    ) -> RepositoryWorkspaceContext:
        """Resolve and validate one control-console repository workspace."""
        source = cls._regular_file(config_path, "control-console configuration")
        values = cls._json_object(source)
        workspace_values = cls._mapping(values, "workspace")
        if set(workspace_values) != {"id", "label"}:
            raise RepositoryWorkspaceError(
                "workspace configuration fields must be id and label"
            )
        identity = WorkspaceIdentity(
            workspace_id=cls._text(workspace_values, "id"),
            label=cls._text(workspace_values, "label"),
        )

        supplied_root = cls._text(values, "repository_root")
        root_path = Path(supplied_root)
        if not root_path.is_absolute():
            root_path = source.parent / root_path
        try:
            canonical_root = root_path.resolve(strict=True)
            worktree = GitRepositoryWorktree.from_canonical_worktree_root(
                canonical_root
            )
        except (OSError, GitRepositoryWorktreeError) as error:
            raise RepositoryWorkspaceError(
                "repository_root must resolve to a canonical Git worktree"
            ) from error
        if not source.is_relative_to(worktree.root):
            raise RepositoryWorkspaceError(
                "control-console configuration must remain inside its worktree"
            )

        documents = cls._mapping(values, "documents")
        configuration_relative = cls._repository_relative(
            cls._text(documents, "configuration_path"),
            "document-family configuration",
        )
        task_configuration_path = cls._contained_regular_file(
            worktree.root,
            worktree.root / configuration_relative,
            "document-family configuration",
        )
        configuration_schema_path = cls._contained_regular_file(
            worktree.root,
            worktree.root / _CONFIGURATION_SCHEMA,
            "document-family configuration schema",
        )
        try:
            validated = JsonDocumentValidator(
                schema_path=configuration_schema_path,
                source_path=task_configuration_path,
            ).validate()
            family_configuration = DocumentFamilyConfiguration.from_mapping(
                values=validated.values
            )
            task_family = family_configuration.require(
                name=DocumentFamilyName.TASKS
            )
        except (KeyError, TypeError, ValueError) as error:
            raise RepositoryWorkspaceError(
                "Tasks document-family configuration is invalid"
            ) from error

        task_source_root = cls._contained_directory(
            worktree.root,
            worktree.root / str(task_family.source_root),
            "Tasks source root",
        )
        task_output_root = cls._contained_directory(
            worktree.root,
            worktree.root / str(task_family.output_root),
            "Tasks output root",
        )
        task_schema_path = cls._contained_regular_file(
            worktree.root,
            worktree.root / str(task_family.schema_path),
            "Tasks schema",
        )
        pi_agent_root = cls._pi_agent_root(environ)
        pi_session_root = cls._canonical_optional_directory(
            pi_agent_root / "sessions",
            "Pi session root",
        )
        pi_session_directory = cls._canonical_optional_directory(
            _pi_default_session_directory(worktree.root, pi_agent_root),
            "Pi worktree session directory",
        )
        return RepositoryWorkspaceContext(
            identity=identity,
            worktree=worktree,
            task_configuration_path=task_configuration_path,
            task_source_root=task_source_root,
            task_output_root=task_output_root,
            task_schema_path=task_schema_path,
            pi_agent_root=pi_agent_root,
            pi_session_root=pi_session_root,
            pi_session_directory=pi_session_directory,
            shared_space_root=worktree.root,
        )

    @staticmethod
    def _json_object(path: Path) -> JsonObject:
        try:
            value = json.loads(
                path.read_text(encoding="utf-8"),
                object_pairs_hook=_unique_object,
            )
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise RepositoryWorkspaceError(
                "control-console configuration is not valid JSON"
            ) from error
        if type(value) is not dict:
            raise RepositoryWorkspaceError(
                "control-console configuration must be an object"
            )
        return cast(JsonObject, value)

    @staticmethod
    def _mapping(values: Mapping[str, object], name: str) -> JsonObject:
        value = values.get(name)
        if type(value) is not dict:
            raise RepositoryWorkspaceError(f"{name} must be an object")
        return cast(JsonObject, value)

    @staticmethod
    def _text(values: Mapping[str, object], name: str) -> str:
        value = values.get(name)
        if type(value) is not str or not value:
            raise RepositoryWorkspaceError(f"{name} must be nonempty text")
        return value

    @staticmethod
    def _repository_relative(value: str, label: str) -> Path:
        path = Path(value)
        if path.is_absolute() or ".." in path.parts:
            raise RepositoryWorkspaceError(
                f"{label} must be a contained repository-relative path"
            )
        return path

    @staticmethod
    def _regular_file(path: Path, label: str) -> Path:
        try:
            canonical = path.resolve(strict=True)
        except OSError as error:
            raise RepositoryWorkspaceError(f"{label} does not exist") from error
        if not canonical.is_file():
            raise RepositoryWorkspaceError(f"{label} must be a regular file")
        return canonical

    @classmethod
    def _contained_regular_file(
        cls,
        root: Path,
        path: Path,
        label: str,
    ) -> Path:
        canonical = cls._regular_file(path, label)
        if not canonical.is_relative_to(root):
            raise RepositoryWorkspaceError(f"{label} escapes the worktree")
        return canonical

    @staticmethod
    def _contained_directory(root: Path, path: Path, label: str) -> Path:
        try:
            canonical = path.resolve(strict=True)
        except OSError as error:
            raise RepositoryWorkspaceError(f"{label} does not exist") from error
        if not canonical.is_relative_to(root):
            raise RepositoryWorkspaceError(f"{label} escapes the worktree")
        if not canonical.is_dir():
            raise RepositoryWorkspaceError(f"{label} must be a directory")
        return canonical

    @classmethod
    def _pi_agent_root(
        cls,
        supplied: Mapping[str, str] | None,
    ) -> Path:
        environment = os.environ if supplied is None else supplied
        home_value = environment.get("HOME")
        home = Path(home_value).expanduser() if home_value else Path.home()
        configured = environment.get("PI_CODING_AGENT_DIR")
        if configured:
            if configured == "~":
                candidate = home
            elif configured.startswith("~/"):
                candidate = home / configured[2:]
            elif configured.startswith("~"):
                raise RepositoryWorkspaceError(
                    "PI_CODING_AGENT_DIR supports only the current-user tilde"
                )
            else:
                candidate = Path(configured)
        else:
            candidate = home / ".pi" / "agent"
        if not candidate.is_absolute():
            raise RepositoryWorkspaceError(
                "PI_CODING_AGENT_DIR must resolve to an absolute path"
            )
        return cls._canonical_optional_directory(candidate, "Pi agent root")

    @staticmethod
    def _canonical_optional_directory(path: Path, label: str) -> Path:
        try:
            canonical = path.resolve(strict=False)
        except OSError as error:
            raise RepositoryWorkspaceError(
                f"{label} could not be resolved"
            ) from error
        if canonical.exists() and not canonical.is_dir():
            raise RepositoryWorkspaceError(f"{label} must be a directory")
        return canonical


def _pi_default_session_directory(cwd: Path, agent_root: Path) -> Path:
    safe_cwd = re.sub(r"[/\\:]", "-", str(cwd).lstrip("/\\"))
    return agent_root / "sessions" / f"--{safe_cwd}--"


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    values: dict[str, object] = {}
    for name, value in pairs:
        if name in values:
            raise RepositoryWorkspaceError(
                f"control-console configuration repeats field {name}"
            )
        values[name] = value
    return values


__all__ = [
    "WORKSPACE_PUBLIC_SCHEMA",
    "WorkspaceIdentity",
    "RepositoryWorkspaceConfiguration",
    "RepositoryWorkspaceContext",
    "RepositoryWorkspaceError",
    "RepositoryWorkspaceResolver",
    "SingleRepositoryWorkspaceResolver",
]
