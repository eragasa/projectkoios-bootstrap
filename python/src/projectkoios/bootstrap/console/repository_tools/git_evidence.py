"""Pinned read-only Git status and diff evidence for repository tools."""

from __future__ import annotations

import threading

from projectkoios.bootstrap.console.config import (
    RepositoryGitEvidenceConfiguration,
)
from projectkoios.bootstrap.console.repository_tools.base import (
    JsonObject,
    PiToolError,
)
from projectkoios.bootstrap.console.repository_tools.filesystem import (
    RepositoryFilesystem,
)
from projectkoios.bootstrap.console.repository_tools.path_policy import (
    RepositoryPathPolicy,
)
from projectkoios.bootstrap.console.repository_tools.result import (
    PiToolResultEncoder,
)
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext
from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    decode,
)
from projectkoios.bootstrap.integrations.git.scope import (
    GitScopeError,
    RepositoryGitScope,
)


class RepositoryGitEvidence:
    """Produce bounded status and explicit-path diff from one pinned scope."""

    def __init__(
        self,
        configuration: RepositoryGitEvidenceConfiguration,
        *,
        workspace: RepositoryWorkspaceContext,
        filesystem: RepositoryFilesystem,
        path_policy: RepositoryPathPolicy,
        results: PiToolResultEncoder,
        git: GitClient | None = None,
    ) -> None:
        if not isinstance(configuration, RepositoryGitEvidenceConfiguration):
            raise TypeError(
                "configuration must be RepositoryGitEvidenceConfiguration"
            )
        self._configuration = configuration
        self._workspace = workspace
        self._filesystem = filesystem
        self._path_policy = path_policy
        self._results = results
        try:
            self._scope = RepositoryGitScope.capture(workspace.worktree.root)
        except GitScopeError as error:
            raise PiToolError("repository Git scope is invalid") from error
        self._git = git or GitClient(
            disable_optional_locks=True,
            preserve_global_config=False,
            timeout_seconds=configuration.timeout_seconds,
        )

    def status(self, cancelled: threading.Event) -> JsonObject:
        self._check_cancelled(cancelled)
        self._require_scope()
        try:
            completed = self._git.run(
                self._workspace.git_scope_root,
                *self._scope.command_prefix(),
                "status",
                "--porcelain=v1",
                "-z",
                "--untracked-files=all",
                "--no-renames",
                max_stdout_bytes=self._configuration.max_stdout_bytes,
                max_stderr_bytes=self._configuration.max_stderr_bytes,
            )
        except GitCommandError as error:
            self._require_scope()
            raise PiToolError("repository Git status failed") from error
        self._require_scope()
        self._check_cancelled(cancelled)
        entries: list[JsonObject] = []
        hidden = 0
        for raw in completed.stdout.split(b"\0"):
            if not raw:
                continue
            if len(raw) < 4 or raw[2:3] != b" ":
                raise PiToolError("repository Git status is invalid")
            try:
                code = raw[:2].decode("ascii", errors="strict")
                path = decode(raw[3:], "Git status path")
                parts = self._path_policy.path_parts(path)
            except (GitCommandError, UnicodeError, PiToolError) as error:
                raise PiToolError("repository Git status is invalid") from error
            if self._path_policy.is_sensitive(parts):
                hidden += 1
                continue
            entries.append({"path": "/".join(parts), "code": code})
            if len(entries) > self._configuration.max_status_entries:
                raise PiToolError("repository Git status exceeds its limit")
        return self._results.encode(
            "git-status",
            {"entries": entries, "hiddenSensitiveEntries": hidden},
        )

    def diff(
        self,
        raw_paths: object,
        cancelled: threading.Event,
    ) -> JsonObject:
        if (
            type(raw_paths) is not list
            or not raw_paths
            or len(raw_paths) > self._configuration.max_diff_paths
        ):
            raise PiToolError("repository Git diff paths are invalid")
        paths: list[str] = []
        for raw in raw_paths:
            if type(raw) is not str:
                raise PiToolError("repository Git diff path is invalid")
            relative = self._path_policy.relative_file(raw)
            self._path_policy.require_readable(relative)
            self._filesystem.require_diff_path(relative)
            paths.append(relative)
        self._check_cancelled(cancelled)
        self._require_scope()
        try:
            completed = self._git.run(
                self._workspace.git_scope_root,
                *self._scope.command_prefix(),
                "diff",
                "--no-ext-diff",
                "--no-textconv",
                "--no-color",
                "--no-renames",
                "--unified=3",
                "HEAD",
                "--",
                *paths,
                max_stdout_bytes=self._configuration.max_stdout_bytes,
                max_stderr_bytes=self._configuration.max_stderr_bytes,
            )
            diff = decode(completed.stdout, "Git diff")
        except GitCommandError as error:
            self._require_scope()
            raise PiToolError("repository Git diff failed") from error
        self._require_scope()
        for path in paths:
            self._filesystem.require_diff_path(path)
        self._check_cancelled(cancelled)
        return self._results.encode("git-diff", {"paths": paths, "diff": diff})

    def _require_scope(self) -> None:
        try:
            self._scope.require_current()
        except GitScopeError as error:
            raise PiToolError("repository Git scope changed") from error

    @staticmethod
    def _check_cancelled(cancelled: threading.Event) -> None:
        if cancelled.is_set():
            raise PiToolError("Pi tool callback was cancelled")


__all__ = ["RepositoryGitEvidence"]
