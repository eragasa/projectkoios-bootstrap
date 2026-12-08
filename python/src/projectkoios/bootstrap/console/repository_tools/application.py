"""Pi callback dispatcher composed from semantic repository-tool services."""

from __future__ import annotations

import threading
from typing import Final

from projectkoios.bootstrap.console.config import (
    SUPPORTED_REPOSITORY_TOOL_NAMES,
    ControlConsoleRepositoryToolConfiguration,
)
from projectkoios.bootstrap.console.repository_tools.base import (
    JsonObject,
    PiToolApplication,
    PiToolError,
)
from projectkoios.bootstrap.console.repository_tools.content import (
    RepositoryContentService,
)
from projectkoios.bootstrap.console.repository_tools.filesystem import (
    RepositoryFilesystem,
)
from projectkoios.bootstrap.console.repository_tools.git_evidence import (
    RepositoryGitEvidence,
)
from projectkoios.bootstrap.console.repository_tools.mutation import (
    RepositoryMutationService,
)
from projectkoios.bootstrap.console.repository_tools.path_policy import (
    RepositoryPathPolicy,
)
from projectkoios.bootstrap.console.repository_tools.result import (
    PiToolResultEncoder,
)
from projectkoios.bootstrap.console.repository_tools.write_lease import (
    RepositoryWriteLease,
)
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext
from projectkoios.bootstrap.integrations.git.client import GitClient

_SUPPORTED_TOOL_NAMES: Final = frozenset(SUPPORTED_REPOSITORY_TOOL_NAMES)
_MUTATING_TOOL_NAMES: Final = frozenset(
    {"projectkoios_edit_file", "projectkoios_write_file"}
)
_GIT_TOOL_NAMES: Final = frozenset(
    {"projectkoios_git_status", "projectkoios_git_diff"}
)


class RepositoryPiToolApplication(PiToolApplication):
    """Dispatch callbacks to narrowly configured repository services."""

    def __init__(
        self,
        *,
        workspace: RepositoryWorkspaceContext,
        configuration: ControlConsoleRepositoryToolConfiguration,
        git: GitClient | None = None,
    ) -> None:
        if not isinstance(
            configuration,
            ControlConsoleRepositoryToolConfiguration,
        ):
            raise TypeError(
                "configuration must be "
                "ControlConsoleRepositoryToolConfiguration"
            )
        enabled_names = configuration.application.enabled_names
        if set(enabled_names) - _SUPPORTED_TOOL_NAMES:
            raise PiToolError("repository tool configuration is unsupported")
        self._workspace = workspace
        self._configuration = configuration.application
        results = PiToolResultEncoder(configuration.results)
        path_policy = RepositoryPathPolicy(
            configuration.path_policy,
            workspace=workspace,
        )
        filesystem = RepositoryFilesystem(
            configuration.filesystem,
            workspace=workspace,
            path_policy=path_policy,
        )
        self._results = results
        self._content = RepositoryContentService(
            configuration.content,
            filesystem=filesystem,
            path_policy=path_policy,
            results=results,
        )
        self._mutation = RepositoryMutationService(
            configuration.mutation,
            filesystem=filesystem,
            path_policy=path_policy,
            results=results,
        )
        self._git_evidence = (
            RepositoryGitEvidence(
                configuration.git_evidence,
                workspace=workspace,
                filesystem=filesystem,
                path_policy=path_policy,
                results=results,
                git=git,
            )
            if _GIT_TOOL_NAMES.intersection(enabled_names)
            else None
        )
        self._lease = (
            RepositoryWriteLease(workspace.worktree.root)
            if _MUTATING_TOOL_NAMES.intersection(enabled_names)
            else None
        )
        self._closed = False

    def tool_names(self) -> tuple[str, ...]:
        return self._configuration.enabled_names

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._lease is not None:
            self._lease.close()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def invoke(
        self,
        *,
        name: str,
        tool_call_id: str,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        self._require_open()
        if (
            type(tool_call_id) is not str
            or not tool_call_id
            or len(tool_call_id)
            > self._configuration.max_tool_call_id_characters
        ):
            raise PiToolError("Pi tool call identifier is invalid")
        if type(arguments) is not dict:
            raise PiToolError("Pi tool arguments are invalid")
        if name not in self._configuration.enabled_names:
            raise PiToolError("Pi tool is not enabled")
        self._check_cancelled(cancelled)
        if name == "projectkoios_workspace":
            self._exact_arguments(arguments, set())
            return self._results.encode(
                "workspace",
                self._workspace.public_mapping(),
            )
        if name == "projectkoios_read_file":
            return self._read(arguments, cancelled)
        if name == "projectkoios_search":
            return self._search(arguments, cancelled)
        if name == "projectkoios_edit_file":
            self._exact_arguments(
                arguments,
                {"path", "expectedSha256", "oldText", "newText"},
            )
            return self._mutation.mutate(
                arguments,
                cancelled,
                exact_edit=True,
            )
        if name == "projectkoios_write_file":
            self._exact_arguments(
                arguments,
                {"path", "content"},
                {"expectedSha256"},
            )
            return self._mutation.mutate(
                arguments,
                cancelled,
                exact_edit=False,
            )
        if name == "projectkoios_git_status":
            self._exact_arguments(arguments, set())
            if self._git_evidence is None:
                raise PiToolError("Pi tool is not enabled")
            return self._git_evidence.status(cancelled)
        if name == "projectkoios_git_diff":
            self._exact_arguments(arguments, {"paths"})
            if self._git_evidence is None:
                raise PiToolError("Pi tool is not enabled")
            return self._git_evidence.diff(arguments.get("paths"), cancelled)
        raise PiToolError("Pi tool is not enabled")

    def _read(
        self,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        self._exact_arguments(arguments, {"path"}, {"startLine", "maxLines"})
        return self._content.read(
            path=self._text(arguments, "path"),
            start_line=self._optional_integer(
                arguments,
                "startLine",
                default=1,
                minimum=1,
            ),
            maximum_lines=self._optional_integer(
                arguments,
                "maxLines",
                default=self._content.default_read_lines,
                minimum=1,
                maximum=self._content.max_read_lines,
            ),
            cancelled=cancelled,
        )

    def _search(
        self,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        self._exact_arguments(
            arguments,
            {"query"},
            {"path", "caseSensitive", "maxResults"},
        )
        supplied_path = arguments.get("path", "")
        if type(supplied_path) is not str:
            raise PiToolError("repository search path is invalid")
        case_sensitive = arguments.get("caseSensitive", True)
        if type(case_sensitive) is not bool:
            raise PiToolError("repository search mode is invalid")
        return self._content.search(
            query=self._text(arguments, "query"),
            path=supplied_path,
            case_sensitive=case_sensitive,
            maximum_results=self._optional_integer(
                arguments,
                "maxResults",
                default=self._content.default_search_results,
                minimum=1,
                maximum=self._content.max_search_results,
            ),
            cancelled=cancelled,
        )

    @staticmethod
    def _exact_arguments(
        arguments: JsonObject,
        required: set[str],
        optional: set[str] | None = None,
    ) -> None:
        allowed = required | (optional or set())
        if set(arguments) - allowed or not required.issubset(arguments):
            raise PiToolError("Pi tool arguments are invalid")

    @staticmethod
    def _text(arguments: JsonObject, name: str) -> str:
        value = arguments.get(name)
        if type(value) is not str or not value:
            raise PiToolError("Pi tool arguments are invalid")
        return value

    @staticmethod
    def _optional_integer(
        arguments: JsonObject,
        name: str,
        *,
        default: int,
        minimum: int,
        maximum: int | None = None,
    ) -> int:
        value = arguments.get(name, default)
        if type(value) is not int or value < minimum:
            raise PiToolError("Pi tool arguments are invalid")
        if maximum is not None and value > maximum:
            raise PiToolError("Pi tool arguments are invalid")
        return value

    @staticmethod
    def _check_cancelled(cancelled: threading.Event) -> None:
        if cancelled.is_set():
            raise PiToolError("Pi tool callback was cancelled")

    def _require_open(self) -> None:
        if self._closed:
            raise PiToolError("Pi tool application is closed")


__all__ = ["RepositoryPiToolApplication"]
