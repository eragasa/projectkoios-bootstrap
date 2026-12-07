"""Python-owned collaboration evidence for the control console."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, cast

from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext
from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    decode,
    one_line,
)
from projectkoios.bootstrap.integrations.process import (
    BoundedProcessError,
    run_bounded_process,
)

_OBSERVER_NAME: Final = "projectkoios-control-console-observer"
_MAX_INTERCOM_BYTES: Final = 512 * 1024
_MAX_GIT_STATUS_BYTES: Final = 512 * 1024
_MAX_GIT_SCALAR_BYTES: Final = 4 * 1024
_MAX_PROCESS_ERROR_BYTES: Final = 64 * 1024
_INTERCOM_TIMEOUT_SECONDS: Final = 3

JsonObject = dict[str, object]


class CollaborationError(RuntimeError):
    """Report unavailable or invalid collaboration evidence."""


@dataclass(frozen=True, slots=True, kw_only=True)
class PublicIntercomSession:
    """Hold the bounded public fields returned by pi-intercom."""

    session_id: str
    name: str
    model: str
    status: str
    cwd: str


class IntercomRosterSource(ABC):
    """Load public live-session evidence from an external observer."""

    @abstractmethod
    def sessions(self) -> tuple[PublicIntercomSession, ...]:
        """Return one validated bounded roster."""


class CollaborationApplication(ABC):
    """Project repository and session evidence for the browser."""

    @abstractmethod
    def snapshot(self) -> JsonObject:
        """Return the current path-free collaboration snapshot."""


class PiIntercomRosterSource(IntercomRosterSource):
    """Invoke the public pi-intercom CLI with bounded process behavior."""

    def __init__(self, *, environment: Mapping[str, str]) -> None:
        self._environment = dict(environment)

    def sessions(self) -> tuple[PublicIntercomSession, ...]:
        """Return the first valid roster from the configured CLI candidates."""
        final_error: BaseException | None = None
        for command in self._command_candidates():
            try:
                payload = self._run(command)
                return parse_public_intercom_roster(payload)
            except (
                BoundedProcessError,
                OSError,
                subprocess.TimeoutExpired,
                CollaborationError,
            ) as error:
                final_error = error
        raise CollaborationError("pi-intercom is unavailable") from final_error

    def _command_candidates(self) -> tuple[str, ...]:
        configured = self._environment.get("PI_INTERCOM_BIN", "").strip()
        if configured:
            return (configured,)
        candidates: list[str] = []
        discovered = shutil.which(
            "pi-intercom", path=self._environment.get("PATH")
        )
        if discovered is not None:
            candidates.append(discovered)
        managed = (
            Path.home()
            / ".pi"
            / "agent"
            / "npm"
            / "node_modules"
            / ".bin"
            / "pi-intercom"
        )
        if managed.is_file() and str(managed) not in candidates:
            candidates.append(str(managed))
        return tuple(candidates)

    def _run(self, command: str) -> bytes:
        completed = run_bounded_process(
            (
                command,
                "list",
                "--json",
                "--name",
                _OBSERVER_NAME,
            ),
            environment=self._environment,
            timeout_seconds=_INTERCOM_TIMEOUT_SECONDS,
            max_stdout_bytes=_MAX_INTERCOM_BYTES,
            max_stderr_bytes=_MAX_PROCESS_ERROR_BYTES,
        )
        if completed.returncode != 0:
            raise CollaborationError("pi-intercom command failed")
        return completed.stdout


class PythonCollaborationApplication(CollaborationApplication):
    """Collect collaboration evidence inside one immutable workspace."""

    def __init__(
        self,
        *,
        workspace: RepositoryWorkspaceContext,
        roster: IntercomRosterSource | None = None,
        git: GitClient | None = None,
        environment: Mapping[str, str] | None = None,
    ) -> None:
        self._workspace = workspace
        supplied_environment = (
            os.environ if environment is None else environment
        )
        self._roster = roster or PiIntercomRosterSource(
            environment=supplied_environment
        )
        self._git = git or GitClient(
            disable_optional_locks=True,
            preserve_global_config=False,
            timeout_seconds=3,
        )

    def snapshot(self) -> JsonObject:
        """Return path-free human, Pi-session, and repository evidence."""
        sessions: list[JsonObject] = []
        session_evidence: JsonObject = {"state": "available"}
        try:
            sessions = self._matching_sessions(self._roster.sessions())
        except CollaborationError:
            session_evidence = {
                "state": "unavailable",
                "reason": "pi-intercom is unavailable",
            }
        return {
            "schema": "projectkoios.control.collaboration:2",
            "workspace": self._workspace.public_mapping(),
            "humans": [
                {
                    "type": "human",
                    "id": "projectkoios-operator",
                    "name": "Project Koios operator",
                    "responsibility": (
                        "Authorization, reviewed task records, and final "
                        "technical decisions"
                    ),
                    "presence": "not-inferred",
                }
            ],
            "sessions": sessions,
            "sessionEvidence": session_evidence,
            "repository": self._repository_evidence(),
        }

    def _matching_sessions(
        self, roster: Sequence[PublicIntercomSession]
    ) -> list[JsonObject]:
        repository_name = self._workspace.worktree.repository.name
        task_prefix = f"{repository_name}:"
        matching: list[JsonObject] = []
        for session in roster:
            if session.name == _OBSERVER_NAME:
                continue
            try:
                canonical_cwd = Path(session.cwd).resolve(strict=True)
            except OSError:
                continue
            if canonical_cwd != self._workspace.worktree.root:
                continue
            matching.append(
                {
                    "type": "pi-session",
                    "id": session.session_id,
                    "name": session.name,
                    "model": session.model,
                    "status": session.status,
                    "workspaceId": self._workspace.identity.workspace_id,
                    "currentTask": (
                        session.name[len(task_prefix) :]
                        if session.name.startswith(task_prefix)
                        else None
                    ),
                }
            )
        return sorted(
            matching,
            key=lambda value: (str(value["name"]), str(value["id"])),
        )

    def _repository_evidence(self) -> JsonObject:
        root = self._workspace.worktree.root
        try:
            branch = one_line(
                self._git.run(
                    root,
                    "rev-parse",
                    "--abbrev-ref",
                    "HEAD",
                    max_stdout_bytes=_MAX_GIT_SCALAR_BYTES,
                    max_stderr_bytes=_MAX_PROCESS_ERROR_BYTES,
                )
            )
            head = one_line(
                self._git.run(
                    root,
                    "rev-parse",
                    "HEAD",
                    max_stdout_bytes=_MAX_GIT_SCALAR_BYTES,
                    max_stderr_bytes=_MAX_PROCESS_ERROR_BYTES,
                )
            )
            status = self._git.run(
                root,
                "status",
                "--porcelain=v1",
                "-z",
                max_stdout_bytes=_MAX_GIT_STATUS_BYTES,
                max_stderr_bytes=_MAX_PROCESS_ERROR_BYTES,
            )
            if len(status.stdout) > _MAX_GIT_STATUS_BYTES:
                raise CollaborationError("Git status exceeds its limit")
            decode(status.stdout, "Git status")
        except GitCommandError as error:
            raise CollaborationError(
                "repository evidence is unavailable"
            ) from error
        return {"branch": branch, "head": head, "dirty": bool(status.stdout)}


def parse_public_intercom_roster(
    payload: bytes | str,
) -> tuple[PublicIntercomSession, ...]:
    """Parse one strict bounded public pi-intercom roster."""
    source = payload.encode() if isinstance(payload, str) else payload
    if len(source) > _MAX_INTERCOM_BYTES:
        raise CollaborationError("pi-intercom roster exceeds its limit")

    def unique(pairs: list[tuple[str, object]]) -> JsonObject:
        result: JsonObject = {}
        for name, value in pairs:
            if name in result:
                raise CollaborationError("pi-intercom roster repeats a field")
            result[name] = value
        return result

    try:
        value = json.loads(source.decode("utf-8"), object_pairs_hook=unique)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise CollaborationError("pi-intercom roster is invalid") from error
    if type(value) is not dict or value.get("ok") is not True:
        raise CollaborationError("pi-intercom roster envelope is invalid")
    raw_sessions = value.get("sessions")
    if type(raw_sessions) is not list:
        raise CollaborationError("pi-intercom sessions are invalid")
    sessions: list[PublicIntercomSession] = []
    for raw in raw_sessions:
        if type(raw) is not dict:
            raise CollaborationError("pi-intercom session is invalid")
        fields = tuple(
            raw.get(name) for name in ("id", "name", "model", "status", "cwd")
        )
        if not all(type(field) is str for field in fields):
            raise CollaborationError("pi-intercom session is invalid")
        session_id, name, model, status, cwd = cast(
            tuple[str, str, str, str, str], fields
        )
        sessions.append(
            PublicIntercomSession(
                session_id=session_id,
                name=name,
                model=model,
                status=status,
                cwd=cwd,
            )
        )
    return tuple(sessions)
