"""Fail-closed discovery of the current repository task context.

The command derives a registry view from Git worktrees, tracked ``docs/tasks``
records, and the live pi-intercom roster.  It never owns or persists runtime
work queues.  A caller may retain the canonical JSON output outside Git and
carry its ``task_context_id`` through a handoff or compacted summary.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)
from projectkoios.bootstrap.integrations.git.worktree.porcelain import (
    GitWorktreePorcelain,
    GitWorktreePorcelainError,
)

_MAX_TASK_FILES = 10_000
_MAX_TASK_BYTES = 4 * 1024 * 1024
_MAX_INTERCOM_BYTES = 4 * 1024 * 1024
_OWNER_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_SESSION_PATTERN = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}:[a-z0-9][a-z0-9-]{0,63}$"
)

CommandRunner = Callable[
    [tuple[str, ...], Mapping[str, str], float],
    subprocess.CompletedProcess[bytes],
]
IntercomResolver = Callable[[Mapping[str, str]], tuple[str, ...]]


class TaskContextError(RuntimeError):
    """A task-context preflight could not produce trustworthy evidence."""

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True, slots=True)
class TaskContextRequest:
    """The exact task pointer a caller wants to verify."""

    repository_root: Path
    worktree: Path | None = None
    task_path: PurePosixPath | None = None
    owner: str | None = None
    session_name: str | None = None
    artifact_root: Path | None = None
    artifact_root_not_applicable: bool = False
    require_verified: bool = False


_GIT = GitClient(disable_optional_locks=True, preserve_global_config=False)


def _run_command(
    command: tuple[str, ...],
    environment: Mapping[str, str],
    timeout_seconds: float,
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        command,
        env=dict(environment),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=timeout_seconds,
        check=False,
    )


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _bounded_error(value: bytes) -> str:
    return os.fsdecode(value[:2_000]).strip()


def _git(repo: Path, *arguments: str) -> bytes:
    try:
        return _GIT.run(str(repo), *arguments).stdout
    except GitCommandError as error:
        raise TaskContextError(str(error)) from error


def _repository_root(path: Path) -> Path:
    try:
        resolved = path.expanduser().resolve(strict=True)
        worktree = GitRepositoryWorktree.from_canonical_worktree_root(resolved)
    except (OSError, GitRepositoryWorktreeError) as error:
        raise TaskContextError(
            f"repository root could not be resolved: {error}"
        ) from error
    top_level = Path(
        os.fsdecode(_git(resolved, "rev-parse", "--show-toplevel")).strip()
    ).resolve(strict=True)
    if top_level != worktree.root:
        raise TaskContextError(
            "repository root must be the exact Git worktree top level"
        )
    return worktree.root


def _worktree_records(repository_root: Path) -> tuple[dict[str, Any], ...]:
    raw = _git(repository_root, "worktree", "list", "--porcelain", "-z")
    try:
        selected = GitRepositoryWorktree.from_canonical_worktree_root(
            repository_root
        )
        records = GitWorktreePorcelain.from_bytes(
            raw,
            repository=selected.repository,
        )
    except (
        GitRepositoryWorktreeError,
        GitWorktreePorcelainError,
    ) as error:
        raise TaskContextError(
            "Git returned malformed worktree evidence"
        ) from error
    normalized: list[dict[str, Any]] = []
    seen: set[Path] = set()
    for worktree in records:
        raw_path = worktree.path
        raw_head = worktree.head
        if raw_head is None:
            raise TaskContextError("Git worktree evidence is incomplete")
        path = Path(raw_path)
        if not path.is_absolute():
            raise TaskContextError("Git reported a non-absolute worktree path")
        resolved = path.resolve(strict=False)
        if resolved in seen:
            raise TaskContextError("Git reported a duplicate worktree path")
        seen.add(resolved)
        branch_ref = worktree.branch_ref
        branch = (
            branch_ref.removeprefix("refs/heads/")
            if branch_ref is not None
            else None
        )
        normalized.append(
            {
                "branch": branch,
                "exists": resolved.is_dir(),
                "head": raw_head,
                "path": str(resolved),
            }
        )
    return tuple(sorted(normalized, key=lambda item: item["path"]))


def _task_records(
    worktrees: tuple[dict[str, Any], ...],
) -> tuple[dict[str, Any], ...]:
    records: list[dict[str, Any]] = []
    total_files = 0
    total_bytes = 0
    for worktree in worktrees:
        if not worktree["exists"]:
            continue
        root = Path(worktree["path"])
        tracked_paths = {
            os.fsdecode(value)
            for value in _git(root, "ls-files", "-z", "--", "docs/tasks").split(
                b"\0"
            )
            if value
        }
        head_paths = {
            os.fsdecode(value)
            for value in _git(
                root,
                "ls-tree",
                "-r",
                "-z",
                "--name-only",
                "HEAD",
                "--",
                "docs/tasks",
            ).split(b"\0")
            if value
        }
        task_root = root / "docs" / "tasks"
        if not task_root.is_dir() or task_root.is_symlink():
            continue
        for directory, directory_names, file_names in os.walk(
            task_root, followlinks=False
        ):
            directory_names[:] = sorted(
                name
                for name in directory_names
                if not (Path(directory) / name).is_symlink()
            )
            for file_name in sorted(file_names):
                if not file_name.endswith(".md"):
                    continue
                path = Path(directory) / file_name
                if path.is_symlink() or not path.is_file():
                    continue
                total_files += 1
                if total_files > _MAX_TASK_FILES:
                    raise TaskContextError(
                        "task registry exceeds its file limit"
                    )
                try:
                    content = path.read_bytes()
                except OSError as error:
                    raise TaskContextError(
                        f"task record could not be read: {path}"
                    ) from error
                total_bytes += len(content)
                if (
                    len(content) > _MAX_TASK_BYTES
                    or total_bytes > _MAX_TASK_BYTES
                ):
                    raise TaskContextError(
                        "task registry exceeds its byte limit"
                    )
                relative_path = path.relative_to(root).as_posix()
                records.append(
                    {
                        "branch": worktree["branch"],
                        "head": worktree["head"],
                        "path": relative_path,
                        "present_at_head": relative_path in head_paths,
                        "sha256": _sha256_bytes(content),
                        "tracked": relative_path in tracked_paths,
                        "worktree": str(root),
                    }
                )
    return tuple(
        sorted(
            records,
            key=lambda item: (item["worktree"], item["path"]),
        )
    )


def _default_intercom_command(
    environment: Mapping[str, str],
) -> tuple[str, ...]:
    explicit = environment.get("PROJECTKOIOS_INTERCOM_EXECUTABLE")
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_absolute() or not path.is_file():
            raise TaskContextError(
                "PROJECTKOIOS_INTERCOM_EXECUTABLE must name an absolute file"
            )
        if path.suffix == ".mjs":
            node = shutil.which("node")
            if node is None:
                raise TaskContextError(
                    "node is required for the configured pi-intercom client",
                    exit_code=127,
                )
            return (str(Path(node).resolve()), str(path.resolve()))
        return (str(path.resolve()),)

    executable = shutil.which("pi-intercom")
    if executable is not None:
        return (str(Path(executable).resolve()),)

    packaged = (
        Path.home()
        / ".pi"
        / "agent"
        / "npm"
        / "node_modules"
        / "pi-intercom"
        / "cli.mjs"
    )
    node = shutil.which("node")
    if packaged.is_file() and node is not None:
        return (str(Path(node).resolve()), str(packaged.resolve()))
    raise TaskContextError(
        "pi-intercom CLI is unavailable; set PROJECTKOIOS_INTERCOM_EXECUTABLE",
        exit_code=127,
    )


def _session_records(
    environment: Mapping[str, str],
    *,
    runner: CommandRunner,
    intercom_resolver: IntercomResolver,
    timeout_seconds: float,
) -> tuple[dict[str, Any], ...]:
    command = (*intercom_resolver(environment), "list", "--json")
    try:
        result = runner(command, environment, timeout_seconds)
    except subprocess.TimeoutExpired as error:
        raise TaskContextError("pi-intercom list timed out") from error
    except OSError as error:
        raise TaskContextError(
            f"pi-intercom could not execute: {error}", exit_code=127
        ) from error
    if result.returncode != 0:
        detail = _bounded_error(result.stderr)
        suffix = f": {detail}" if detail else ""
        raise TaskContextError(f"pi-intercom list failed{suffix}")
    if len(result.stdout) > _MAX_INTERCOM_BYTES:
        raise TaskContextError("pi-intercom roster exceeds its byte limit")
    try:
        payload: Any = json.loads(result.stdout)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise TaskContextError("pi-intercom returned invalid JSON") from error
    if not isinstance(payload, dict) or payload.get("ok") is not True:
        raise TaskContextError("pi-intercom returned unsuccessful evidence")
    sessions = payload.get("sessions")
    if not isinstance(sessions, list):
        raise TaskContextError("pi-intercom roster is missing sessions")
    normalized: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for session in sessions:
        if not isinstance(session, dict):
            raise TaskContextError("pi-intercom returned an invalid session")
        name = session.get("name")
        session_id = session.get("id")
        cwd = session.get("cwd")
        status = session.get("status")
        if (
            not isinstance(name, str)
            or not isinstance(session_id, str)
            or session_id in seen_ids
            or not isinstance(cwd, str)
            or not os.path.isabs(cwd)
            or not isinstance(status, str)
        ):
            raise TaskContextError("pi-intercom returned an invalid session")
        seen_ids.add(session_id)
        normalized.append(
            {
                "cwd": str(Path(cwd).resolve(strict=False)),
                "id": session_id,
                "name": name,
                "status": status,
            }
        )
    return tuple(
        sorted(normalized, key=lambda item: (item["name"], item["id"]))
    )


def _normalized_task_path(value: PurePosixPath | None) -> str | None:
    if value is None:
        return None
    if value.is_absolute() or ".." in value.parts or not value.parts:
        raise TaskContextError(
            "task path must be a safe repository-relative path"
        )
    normalized = value.as_posix()
    if not normalized.startswith("docs/tasks/") or not normalized.endswith(
        ".md"
    ):
        raise TaskContextError(
            "task path must identify Markdown under docs/tasks"
        )
    return normalized


def _resolved_optional_path(path: Path | None, *, label: str) -> Path | None:
    if path is None:
        return None
    try:
        resolved = path.expanduser().resolve(strict=True)
    except OSError as error:
        raise TaskContextError(
            f"{label} could not be resolved: {error}"
        ) from error
    return resolved


def build_task_context(
    request: TaskContextRequest,
    *,
    environ: Mapping[str, str] | None = None,
    runner: CommandRunner = _run_command,
    intercom_resolver: IntercomResolver = _default_intercom_command,
    timeout_seconds: float = 10.0,
) -> dict[str, Any]:
    """Derive and optionally verify one task-context pointer."""
    environment = dict(os.environ if environ is None else environ)
    repository_root = _repository_root(request.repository_root)
    owner = request.owner
    if owner is not None and _OWNER_PATTERN.fullmatch(owner) is None:
        raise TaskContextError("owner must be a safe repository identifier")
    if request.session_name is not None and (
        _SESSION_PATTERN.fullmatch(request.session_name) is None
    ):
        raise TaskContextError(
            "session name must have exact <repository>:<task> form"
        )
    if (
        request.artifact_root is not None
        and request.artifact_root_not_applicable
    ):
        raise TaskContextError(
            "artifact root and artifact-root-not-applicable are mutually "
            "exclusive"
        )

    worktrees = _worktree_records(repository_root)
    tasks = _task_records(worktrees)
    sessions = _session_records(
        environment,
        runner=runner,
        intercom_resolver=intercom_resolver,
        timeout_seconds=timeout_seconds,
    )
    worktree_paths = {Path(item["path"]): item for item in worktrees}
    selected_worktree_path = _resolved_optional_path(
        request.worktree, label="worktree"
    )
    selected_worktree = (
        worktree_paths.get(selected_worktree_path)
        if selected_worktree_path is not None
        else None
    )
    task_path = _normalized_task_path(request.task_path)
    selected_task = None
    if selected_worktree is not None and task_path is not None:
        selected_task = next(
            (
                item
                for item in tasks
                if item["worktree"] == selected_worktree["path"]
                and item["path"] == task_path
            ),
            None,
        )

    selected_sessions = tuple(
        session
        for session in sessions
        if request.session_name is not None
        and session["name"] == request.session_name
    )
    selected_session = (
        selected_sessions[0] if len(selected_sessions) == 1 else None
    )

    artifact_root = _resolved_optional_path(
        request.artifact_root, label="artifact root"
    )
    artifact_outside_worktrees = None
    if artifact_root is not None:
        artifact_outside_worktrees = all(
            not artifact_root.is_relative_to(path) for path in worktree_paths
        )

    checks = {
        "artifact_root_explicit": artifact_root is not None
        or request.artifact_root_not_applicable,
        "artifact_root_outside_worktrees": artifact_outside_worktrees
        if artifact_root is not None
        else request.artifact_root_not_applicable,
        "owner_matches_repository": owner == repository_root.name,
        "session_cwd_is_registered_worktree": (
            selected_session is not None
            and Path(selected_session["cwd"]) in worktree_paths
        ),
        "session_unique": len(selected_sessions) == 1,
        "task_exists_in_selected_worktree": selected_task is not None,
        "task_is_tracked": (
            selected_task is not None and selected_task["tracked"] is True
        ),
        "worktree_is_registered": selected_worktree is not None,
    }
    verified = all(checks.values())

    registry_body = {
        "repository_root": str(repository_root),
        "sessions": sessions,
        "tasks": tasks,
        "worktrees": worktrees,
    }
    registry_id = "task-registry:sha256:" + _sha256_bytes(
        _canonical_bytes(registry_body)
    )
    selected_body = {
        "artifact_root": None if artifact_root is None else str(artifact_root),
        "artifact_root_not_applicable": request.artifact_root_not_applicable,
        "owner": owner,
        "session": selected_session,
        "task": selected_task,
        "worktree": selected_worktree,
    }
    pointer_body = {
        "checks": checks,
        "registry_id": registry_id,
        "repository": repository_root.name,
        "selected": selected_body,
        "verified": verified,
    }
    task_context_id = "task-context:sha256:" + _sha256_bytes(
        _canonical_bytes(pointer_body)
    )
    result = {
        "contract": "projectkoios.bootstrap.task-context",
        "schema_version": 1,
        "task_context_id": task_context_id,
        **pointer_body,
        "registry": registry_body,
    }
    if request.require_verified and not verified:
        failed = ", ".join(
            name for name, passed in checks.items() if not passed
        )
        raise TaskContextError(
            f"task context is unverified: {failed}", exit_code=3
        )
    return result


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task-context",
        description=(
            "derive a fail-closed task pointer from linked worktrees, "
            "docs/tasks records, and live pi-intercom sessions"
        ),
    )
    parser.add_argument("--repository-root", type=Path, required=True)
    parser.add_argument("--worktree", type=Path)
    parser.add_argument("--task-path", type=PurePosixPath)
    parser.add_argument("--owner")
    parser.add_argument("--session")
    artifact = parser.add_mutually_exclusive_group()
    artifact.add_argument("--artifact-root", type=Path)
    artifact.add_argument("--no-artifact-root", action="store_true")
    parser.add_argument("--require-verified", action="store_true")
    return parser


class TaskContextCommand:
    """Parse, derive, and render one fail-closed task-context pointer."""

    def run(self, argv: Sequence[str] | None = None) -> int:
        """Execute the task-context command.

        Parameters
        ----------
        argv
            Command arguments excluding the executable name. ``None`` uses the
            current process arguments.

        Returns
        -------
        int
            Zero on success or the bounded task-context error status.
        """
        arguments = _parser().parse_args(argv)
        request = TaskContextRequest(
            repository_root=arguments.repository_root,
            worktree=arguments.worktree,
            task_path=arguments.task_path,
            owner=arguments.owner,
            session_name=arguments.session,
            artifact_root=arguments.artifact_root,
            artifact_root_not_applicable=arguments.no_artifact_root,
            require_verified=arguments.require_verified,
        )
        try:
            result = build_task_context(request)
        except TaskContextError as error:
            print(f"error: {error}", file=sys.stderr)
            return error.exit_code
        sys.stdout.buffer.write(_canonical_bytes(result) + b"\n")
        return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Execute the task-context command."""
    return TaskContextCommand().run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
