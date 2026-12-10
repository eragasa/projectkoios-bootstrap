"""Bounded repository text reading and literal search."""

from __future__ import annotations

import hashlib
import threading

from projectkoios.bootstrap.console.config import RepositoryContentConfiguration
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


class RepositoryContentService:
    """Read and search UTF-8 repository content through contained access."""

    def __init__(
        self,
        configuration: RepositoryContentConfiguration,
        *,
        filesystem: RepositoryFilesystem,
        path_policy: RepositoryPathPolicy,
        results: PiToolResultEncoder,
    ) -> None:
        if not isinstance(configuration, RepositoryContentConfiguration):
            raise TypeError(
                "configuration must be RepositoryContentConfiguration"
            )
        self._configuration = configuration
        self._filesystem = filesystem
        self._path_policy = path_policy
        self._results = results

    def read(
        self,
        *,
        path: str,
        start_line: int,
        maximum_lines: int,
        cancelled: threading.Event,
    ) -> JsonObject:
        relative = self._path_policy.relative_file(path)
        self._path_policy.require_readable(relative)
        payload = self._filesystem.read_relative_bytes(relative, cancelled)
        try:
            text = payload.decode("utf-8", errors="strict")
        except UnicodeDecodeError as error:
            raise PiToolError("repository file is not UTF-8 text") from error
        lines = text.splitlines(keepends=True)
        selected_lines = lines[start_line - 1 : start_line - 1 + maximum_lines]
        return self._results.encode(
            "read",
            {
                "path": relative,
                "sha256": hashlib.sha256(payload).hexdigest(),
                "byteCount": len(payload),
                "startLine": start_line,
                "returnedLines": len(selected_lines),
                "totalLines": len(lines),
                "truncated": start_line - 1 + maximum_lines < len(lines),
                "text": "".join(selected_lines),
            },
        )

    def search(
        self,
        *,
        query: str,
        path: str,
        case_sensitive: bool,
        maximum_results: int,
        cancelled: threading.Event,
    ) -> JsonObject:
        if (
            len(query) > self._configuration.max_query_characters
            or "\x00" in query
        ):
            raise PiToolError("repository search query is invalid")
        directory = self._path_policy.relative_directory(path)
        if directory:
            self._path_policy.require_readable(directory)
        needle = query if case_sensitive else query.casefold()
        results: list[JsonObject] = []
        searched_files = 0
        truncated = False
        for relative, payload in self._filesystem.text_files(
            directory,
            cancelled,
        ):
            searched_files += 1
            if searched_files > self._configuration.max_search_files:
                truncated = True
                break
            try:
                text = payload.decode("utf-8", errors="strict")
            except UnicodeDecodeError:
                continue
            for line_number, line in enumerate(text.splitlines(), start=1):
                self._check_cancelled(cancelled)
                haystack = line if case_sensitive else line.casefold()
                column = haystack.find(needle)
                if column < 0:
                    continue
                snippet_start = max(
                    0,
                    column - self._configuration.search_context_characters,
                )
                results.append(
                    {
                        "path": relative,
                        "line": line_number,
                        "column": column + 1,
                        "textStartColumn": snippet_start + 1,
                        "text": line[
                            snippet_start : snippet_start
                            + self._configuration.max_search_line_characters
                        ],
                    }
                )
                if len(results) >= maximum_results:
                    truncated = True
                    break
            if len(results) >= maximum_results:
                break
        return self._results.encode(
            "search",
            {
                "query": query,
                "path": directory,
                "caseSensitive": case_sensitive,
                "searchedFiles": min(
                    searched_files,
                    self._configuration.max_search_files,
                ),
                "results": results,
                "truncated": truncated,
            },
        )

    @property
    def default_read_lines(self) -> int:
        return self._configuration.default_read_lines

    @property
    def max_read_lines(self) -> int:
        return self._configuration.max_read_lines

    @property
    def default_search_results(self) -> int:
        return self._configuration.default_search_results

    @property
    def max_search_results(self) -> int:
        return self._configuration.max_search_results

    @staticmethod
    def _check_cancelled(cancelled: threading.Event) -> None:
        if cancelled.is_set():
            raise PiToolError("Pi tool callback was cancelled")


__all__ = ["RepositoryContentService"]
