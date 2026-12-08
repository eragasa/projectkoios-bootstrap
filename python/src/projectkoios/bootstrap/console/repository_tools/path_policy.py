"""Repository-relative path parsing and protected-record policy."""

from __future__ import annotations

import re
from collections.abc import Sequence

from projectkoios.bootstrap.console.config import (
    RepositoryPathPolicyConfiguration,
)
from projectkoios.bootstrap.console.repository_tools.base import PiToolError
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext


class RepositoryPathPolicy:
    """Validate contained paths and repository-specific access policy."""

    def __init__(
        self,
        configuration: RepositoryPathPolicyConfiguration,
        *,
        workspace: RepositoryWorkspaceContext,
    ) -> None:
        if not isinstance(configuration, RepositoryPathPolicyConfiguration):
            raise TypeError(
                "configuration must be RepositoryPathPolicyConfiguration"
            )
        self._configuration = configuration
        self._workspace = workspace

    def relative_file(self, value: str) -> str:
        parts = self.path_parts(value)
        if not parts:
            raise PiToolError("repository file path is invalid")
        return "/".join(parts)

    def relative_directory(self, value: str) -> str:
        if value == "":
            return ""
        return "/".join(self.path_parts(value))

    def path_parts(self, value: str) -> tuple[str, ...]:
        if (
            type(value) is not str
            or not value
            or len(value) > self._configuration.max_path_characters
            or value.startswith("/")
            or re.match(r"^[A-Za-z]:/", value) is not None
            or "\\" in value
            or "\x00" in value
        ):
            raise PiToolError("repository path is invalid")
        parts = tuple(value.split("/"))
        if any(
            not part
            or part in {".", ".."}
            or any(ord(character) < 32 for character in part)
            for part in parts
        ):
            raise PiToolError("repository path is invalid")
        return parts

    def require_readable(self, relative: str) -> None:
        if self.is_sensitive(tuple(relative.split("/"))):
            raise PiToolError("repository path is protected")

    def require_writable(self, relative: str) -> None:
        parts = tuple(relative.split("/"))
        lowered = tuple(part.lower() for part in parts)
        self.require_readable(relative)
        if (
            lowered[-1] == "agents.md"
            or lowered[-1]
            in tuple(
                value.lower()
                for value in self._configuration.protected_basenames
            )
            or any(
                lowered[: len(prefix)] == prefix
                for prefix in self._configuration.protected_prefix_parts
            )
        ):
            raise PiToolError("repository path is protected")
        if lowered in self._configuration.protected_path_parts:
            raise PiToolError("repository path is protected")

    def is_sensitive(self, parts: Sequence[str]) -> bool:
        lowers = tuple(part.lower() for part in parts)
        if ".git" in lowers:
            return True
        sensitive_names = tuple(
            value.lower() for value in self._configuration.sensitive_names
        )
        sensitive_prefixes = tuple(
            value.lower()
            for value in self._configuration.sensitive_name_prefixes
        )
        sensitive_suffixes = tuple(
            value.lower() for value in self._configuration.sensitive_suffixes
        )
        name = lowers[-1] if lowers else ""
        return any(
            value in sensitive_names or value.startswith(sensitive_prefixes)
            for value in lowers
        ) or name.endswith(sensitive_suffixes)


__all__ = ["RepositoryPathPolicy"]
