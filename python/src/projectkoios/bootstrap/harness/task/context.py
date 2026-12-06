"""Pure composition of supplied task, Git, and live-session evidence."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Self, cast

from projectkoios.serialization.mapping_json import TypedJsonMappingSerializer
from projectkoios.serialization.records import BaseTypedRecord
from projectkoios.serialization.typed_values import SerializableValue

_OWNER_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_SESSION_PATTERN = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}:[a-z0-9][a-z0-9-]{0,63}$"
)


class TaskContextError(RuntimeError):
    """Supplied evidence could not form a trustworthy task context."""

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True, slots=True)
class TaskContextRequest(BaseTypedRecord):
    """The exact task pointer a caller wants to verify."""

    repository_root: str
    worktree: str | None = None
    task_path: str | None = None
    owner: str | None = None
    session_name: str | None = None
    artifact_root: str | None = None
    artifact_root_not_applicable: bool = False
    require_verified: bool = False

    def __post_init__(self) -> None:
        if not _absolute(self.repository_root):
            raise TaskContextError("repository root must be absolute")
        for name, value in (
            ("worktree", self.worktree),
            ("artifact root", self.artifact_root),
        ):
            if value is not None and not _absolute(value):
                raise TaskContextError(f"{name} must be absolute")
        if (
            self.owner is not None
            and _OWNER_PATTERN.fullmatch(self.owner) is None
        ):
            raise TaskContextError("owner must be a safe repository identifier")
        if self.session_name is not None and (
            _SESSION_PATTERN.fullmatch(self.session_name) is None
        ):
            raise TaskContextError(
                "session name must have exact <repository>:<task> form"
            )
        if self.artifact_root is not None and self.artifact_root_not_applicable:
            raise TaskContextError(
                "artifact root and artifact-root-not-applicable are mutually "
                "exclusive"
            )
        _normalized_task_path(self.task_path)

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "artifact_root": self.artifact_root,
            "artifact_root_not_applicable": self.artifact_root_not_applicable,
            "owner": self.owner,
            "repository_root": self.repository_root,
            "require_verified": self.require_verified,
            "session_name": self.session_name,
            "task_path": self.task_path,
            "worktree": self.worktree,
        }

    @classmethod
    def _from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        _exact_fields(
            values,
            {
                "artifact_root",
                "artifact_root_not_applicable",
                "owner",
                "repository_root",
                "require_verified",
                "session_name",
                "task_path",
                "worktree",
            },
        )
        return cls(
            repository_root=_text(values, "repository_root"),
            worktree=_optional_text(values, "worktree"),
            task_path=_optional_text(values, "task_path"),
            owner=_optional_text(values, "owner"),
            session_name=_optional_text(values, "session_name"),
            artifact_root=_optional_text(values, "artifact_root"),
            artifact_root_not_applicable=_boolean(
                values, "artifact_root_not_applicable"
            ),
            require_verified=_boolean(values, "require_verified"),
        )


@dataclass(frozen=True, slots=True)
class TaskContextEvidence(BaseTypedRecord):
    """Neutral Git/file and pi-intercom evidence supplied by a bridge peer."""

    repository_root: str
    worktrees: tuple[Mapping[str, SerializableValue], ...]
    tasks: tuple[Mapping[str, SerializableValue], ...]
    sessions: tuple[Mapping[str, SerializableValue], ...]

    def __post_init__(self) -> None:
        if not _absolute(self.repository_root):
            raise TaskContextError("evidence repository root must be absolute")
        worktrees = _validate_worktrees(self.worktrees)
        if self.repository_root not in worktrees:
            raise TaskContextError(
                "evidence repository root is not a registered worktree"
            )
        _validate_tasks(self.tasks, worktrees)
        _validate_sessions(self.sessions)

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "repository_root": self.repository_root,
            "sessions": [dict(item) for item in self.sessions],
            "tasks": [dict(item) for item in self.tasks],
            "worktrees": [dict(item) for item in self.worktrees],
        }

    @classmethod
    def _from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        _exact_fields(
            values, {"repository_root", "sessions", "tasks", "worktrees"}
        )
        return cls(
            repository_root=_text(values, "repository_root"),
            sessions=_mapping_tuple(values, "sessions"),
            tasks=_mapping_tuple(values, "tasks"),
            worktrees=_mapping_tuple(values, "worktrees"),
        )

    @classmethod
    def from_bridge(cls, value: object) -> Self:
        """Validate one ordinary JSON object received from TypeScript."""
        if not isinstance(value, Mapping):
            raise TaskContextError("bridge evidence must be an object")
        try:
            return cls.from_dict(value)  # type: ignore[arg-type]
        except (TypeError, ValueError) as error:
            raise TaskContextError(
                f"bridge evidence is invalid: {error}"
            ) from error


@dataclass(frozen=True, slots=True)
class TaskContextDocument(BaseTypedRecord):
    """One canonical registry snapshot and selected task pointer."""

    values: Mapping[str, SerializableValue]

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return self.values

    @classmethod
    def _from_mapping(cls, values: Mapping[str, SerializableValue]) -> Self:
        return cls(values=dict(values))


def compose_task_context(
    request: TaskContextRequest,
    evidence: TaskContextEvidence,
) -> TaskContextDocument:
    """Verify a request solely from already supplied immutable evidence."""
    if request.repository_root != evidence.repository_root:
        raise TaskContextError(
            "requested repository root does not match bridge evidence"
        )
    repository = Path(evidence.repository_root).name
    worktrees = sorted(
        (dict(item) for item in evidence.worktrees),
        key=lambda item: str(item["path"]),
    )
    tasks = sorted(
        (dict(item) for item in evidence.tasks),
        key=lambda item: (str(item["worktree"]), str(item["path"])),
    )
    sessions = sorted(
        (dict(item) for item in evidence.sessions),
        key=lambda item: (str(item["name"]), str(item["id"])),
    )
    worktree_by_path = {str(item["path"]): item for item in worktrees}
    selected_worktree = (
        worktree_by_path.get(request.worktree)
        if request.worktree is not None
        else None
    )
    normalized_task_path = _normalized_task_path(request.task_path)
    selected_task = None
    if selected_worktree is not None and normalized_task_path is not None:
        selected_task = next(
            (
                item
                for item in tasks
                if item["worktree"] == selected_worktree["path"]
                and item["path"] == normalized_task_path
            ),
            None,
        )
    selected_sessions = [
        item
        for item in sessions
        if request.session_name is not None
        and item["name"] == request.session_name
    ]
    selected_session = (
        selected_sessions[0] if len(selected_sessions) == 1 else None
    )
    artifact_outside_worktrees: bool | None = None
    if request.artifact_root is not None:
        artifact = Path(request.artifact_root)
        artifact_outside_worktrees = all(
            not artifact.is_relative_to(Path(path)) for path in worktree_by_path
        )

    selected_session_worktree = (
        worktree_by_path.get(str(selected_session["cwd"]))
        if selected_session is not None
        else None
    )
    checks = {
        "artifact_root_explicit": request.artifact_root is not None
        or request.artifact_root_not_applicable,
        "artifact_root_outside_worktrees": artifact_outside_worktrees
        if request.artifact_root is not None
        else request.artifact_root_not_applicable,
        "owner_matches_repository": request.owner == repository,
        "session_cwd_is_registered_worktree": selected_session_worktree
        is not None
        and selected_session_worktree["exists"] is True,
        "session_unique": len(selected_sessions) == 1,
        "task_exists_in_selected_worktree": selected_task is not None,
        "task_is_tracked": selected_task is not None
        and selected_task["tracked"] is True,
        "worktree_exists": selected_worktree is not None
        and selected_worktree["exists"] is True,
        "worktree_is_registered": selected_worktree is not None,
    }
    verified = all(checks.values())
    registry_body: dict[str, SerializableValue] = {
        "repository_root": evidence.repository_root,
        "sessions": cast(SerializableValue, sessions),
        "tasks": cast(SerializableValue, tasks),
        "worktrees": cast(SerializableValue, worktrees),
    }
    registry_id = "task-registry:sha256:" + _sha256_mapping(registry_body)
    selected_body: dict[str, SerializableValue] = {
        "artifact_root": request.artifact_root,
        "artifact_root_not_applicable": request.artifact_root_not_applicable,
        "owner": request.owner,
        "session": selected_session,
        "task": selected_task,
        "worktree": selected_worktree,
    }
    pointer_body: dict[str, SerializableValue] = {
        "checks": checks,
        "registry_id": registry_id,
        "repository": repository,
        "selected": selected_body,
        "verified": verified,
    }
    task_context_id = "task-context:sha256:" + _sha256_mapping(pointer_body)
    if request.require_verified and not verified:
        failed = ", ".join(
            name for name, passed in checks.items() if not passed
        )
        raise TaskContextError(
            f"task context is unverified: {failed}", exit_code=3
        )
    return TaskContextDocument(
        values={
            "checks": checks,
            "contract": "projectkoios.bootstrap.task-context",
            "registry": registry_body,
            "registry_id": registry_id,
            "repository": repository,
            "schema_version": 1,
            "selected": selected_body,
            "task_context_id": task_context_id,
            "verified": verified,
        }
    )


def canonical_task_context_bytes(value: TaskContextDocument) -> bytes:
    """Serialize through the shared Project Koios typed-record boundary."""
    if not isinstance(value, TaskContextDocument):
        raise TypeError("value must be a TaskContextDocument")
    return value.to_json()


def _sha256_mapping(value: Mapping[str, SerializableValue]) -> str:
    return hashlib.sha256(
        TypedJsonMappingSerializer().serialize(value)
    ).hexdigest()


def _normalized_task_path(value: str | None) -> str | None:
    if value is None:
        return None
    if type(value) is not str:
        raise TaskContextError("task path must be text")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise TaskContextError(
            "task path must be a safe repository-relative path"
        )
    normalized = path.as_posix()
    if not normalized.startswith("docs/tasks/") or not normalized.endswith(
        ".md"
    ):
        raise TaskContextError(
            "task path must identify Markdown under docs/tasks"
        )
    return normalized


def _validate_worktrees(
    values: tuple[Mapping[str, SerializableValue], ...],
) -> dict[str, Mapping[str, SerializableValue]]:
    seen: dict[str, Mapping[str, SerializableValue]] = {}
    for value in values:
        _exact_fields(value, {"branch", "exists", "head", "path"})
        path = _text(value, "path")
        if not _absolute(path) or path in seen:
            raise TaskContextError("worktree evidence has an invalid path")
        branch = _optional_text(value, "branch")
        if branch == "":
            raise TaskContextError("worktree evidence has an empty branch")
        head = _text(value, "head")
        if re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", head) is None:
            raise TaskContextError("worktree evidence has an invalid HEAD")
        _boolean(value, "exists")
        seen[path] = value
    return seen


def _validate_tasks(
    values: tuple[Mapping[str, SerializableValue], ...],
    worktrees: Mapping[str, Mapping[str, SerializableValue]],
) -> None:
    seen: set[tuple[str, str]] = set()
    for value in values:
        _exact_fields(
            value,
            {
                "branch",
                "head",
                "path",
                "present_at_head",
                "sha256",
                "tracked",
                "worktree",
            },
        )
        branch = _optional_text(value, "branch")
        if branch == "":
            raise TaskContextError("task evidence has an empty branch")
        head = _text(value, "head")
        path = _text(value, "path")
        if _normalized_task_path(path) != path:
            raise TaskContextError("task evidence has a noncanonical path")
        digest = _text(value, "sha256")
        if re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            raise TaskContextError("task evidence has an invalid sha256")
        worktree_path = _text(value, "worktree")
        worktree = worktrees.get(worktree_path)
        identity = (worktree_path, path)
        if not _absolute(worktree_path) or worktree is None or identity in seen:
            raise TaskContextError("task evidence has an invalid worktree")
        if (
            worktree["exists"] is not True
            or worktree["head"] != head
            or worktree["branch"] != branch
        ):
            raise TaskContextError("task evidence conflicts with its worktree")
        seen.add(identity)
        _boolean(value, "present_at_head")
        _boolean(value, "tracked")


def _validate_sessions(
    values: tuple[Mapping[str, SerializableValue], ...],
) -> None:
    seen: set[str] = set()
    for value in values:
        _exact_fields(value, {"cwd", "id", "name", "status"})
        cwd = _text(value, "cwd")
        session_id = _text(value, "id")
        if not _absolute(cwd) or not session_id or session_id in seen:
            raise TaskContextError("session evidence is invalid")
        seen.add(session_id)
        if not _text(value, "name") or not _text(value, "status"):
            raise TaskContextError("session evidence is invalid")


def _mapping_tuple(
    values: Mapping[str, SerializableValue], name: str
) -> tuple[Mapping[str, SerializableValue], ...]:
    value = values.get(name)
    if not isinstance(value, (list, tuple)):
        raise TypeError(f"{name} must be a sequence")
    result: list[Mapping[str, SerializableValue]] = []
    for item in value:
        if not isinstance(item, Mapping):
            raise TypeError(f"{name} items must be mappings")
        result.append(dict(item))
    return tuple(result)


def _exact_fields(
    values: Mapping[str, SerializableValue], expected: set[str]
) -> None:
    if set(values) != expected:
        raise ValueError("record fields do not match the contract")


def _text(values: Mapping[str, SerializableValue], name: str) -> str:
    value = values.get(name)
    if type(value) is not str:
        raise TypeError(f"{name} must be text")
    return value


def _optional_text(
    values: Mapping[str, SerializableValue], name: str
) -> str | None:
    value = values.get(name)
    if value is not None and type(value) is not str:
        raise TypeError(f"{name} must be text or null")
    return value


def _boolean(values: Mapping[str, SerializableValue], name: str) -> bool:
    value = values.get(name)
    if type(value) is not bool:
        raise TypeError(f"{name} must be boolean")
    return value


def _absolute(value: str) -> bool:
    return type(value) is str and Path(value).is_absolute()
