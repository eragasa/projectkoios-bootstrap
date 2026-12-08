"""Python-owned contained repository effects for TypeScript Pi proxy tools."""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import secrets
import stat
import tempfile
import threading
from abc import ABC, abstractmethod
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Final, cast

from projectkoios.bootstrap.console.config import (
    ControlConsoleRepositoryToolConfiguration,
)
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext
from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    decode,
)

JsonObject = dict[str, object]

_SHA256 = re.compile(r"^[0-9a-f]{64}$", re.ASCII)
_SUPPORTED_TOOL_NAMES: Final = frozenset(
    {
        "projectkoios_workspace",
        "projectkoios_read_file",
        "projectkoios_search",
        "projectkoios_edit_file",
        "projectkoios_write_file",
        "projectkoios_git_status",
        "projectkoios_git_diff",
    }
)


class PiToolError(RuntimeError):
    """Report a bounded path-free Pi repository-tool failure."""


class PiToolApplication(ABC):
    """Define the Python-owned effect boundary for Pi proxy tools."""

    @abstractmethod
    def tool_names(self) -> tuple[str, ...]:
        """Return the exact TypeScript proxy definitions enabled by Python."""

    @abstractmethod
    def invoke(
        self,
        *,
        name: str,
        tool_call_id: str,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        """Execute one bounded callback and return a Pi tool result."""

    @abstractmethod
    def close(self) -> None:
        """Release disposable process-local and operating-system resources."""


class RepositoryPiToolApplication(PiToolApplication):
    """Expose reviewed contained repository operations through Pi callbacks."""

    def __init__(
        self,
        *,
        workspace: RepositoryWorkspaceContext,
        limits: ControlConsoleRepositoryToolConfiguration,
        git: GitClient | None = None,
    ) -> None:
        unsupported = set(limits.enabled_names) - _SUPPORTED_TOOL_NAMES
        if unsupported:
            raise PiToolError("repository tool configuration is unsupported")
        self._workspace = workspace
        self._limits = limits
        self._git = git or GitClient(
            disable_optional_locks=True,
            preserve_global_config=False,
            timeout_seconds=limits.git_timeout_seconds,
        )
        self._mutation_lock = threading.Lock()
        self._lease = _RepositoryWriteLease(workspace.worktree.root)
        self._closed = False

    def tool_names(self) -> tuple[str, ...]:
        """Enable only the reviewed repository proxy definitions."""
        return self._limits.enabled_names

    def close(self) -> None:
        """Release the one-writable-agent lease idempotently."""
        if self._closed:
            return
        self._closed = True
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
        """Dispatch one strict bounded operation without shell authority."""
        self._require_open()
        if (
            type(tool_call_id) is not str
            or not tool_call_id
            or len(tool_call_id) > self._limits.max_tool_call_id_characters
        ):
            raise PiToolError("Pi tool call identifier is invalid")
        if type(arguments) is not dict:
            raise PiToolError("Pi tool arguments are invalid")
        if name not in self._limits.enabled_names:
            raise PiToolError("Pi tool is not enabled")
        self._check_cancelled(cancelled)
        if name == "projectkoios_workspace":
            self._exact_arguments(arguments, set())
            return self._result("workspace", self._workspace.public_mapping())
        if name == "projectkoios_read_file":
            return self._read(arguments, cancelled)
        if name == "projectkoios_search":
            return self._search(arguments, cancelled)
        if name == "projectkoios_edit_file":
            return self._mutate(arguments, cancelled, exact_edit=True)
        if name == "projectkoios_write_file":
            return self._mutate(arguments, cancelled, exact_edit=False)
        if name == "projectkoios_git_status":
            return self._git_status(arguments, cancelled)
        if name == "projectkoios_git_diff":
            return self._git_diff(arguments, cancelled)
        raise PiToolError("Pi tool is not enabled")

    def _read(
        self, arguments: JsonObject, cancelled: threading.Event
    ) -> JsonObject:
        self._exact_arguments(arguments, {"path"}, {"startLine", "maxLines"})
        relative = self._relative_file(self._text(arguments, "path"))
        self._require_readable(relative)
        start_line = self._optional_integer(
            arguments, "startLine", default=1, minimum=1
        )
        maximum_lines = self._optional_integer(
            arguments,
            "maxLines",
            default=self._limits.default_read_lines,
            minimum=1,
            maximum=self._limits.max_read_lines,
        )
        payload = self._read_relative_bytes(relative, cancelled)
        try:
            text = payload.decode("utf-8", errors="strict")
        except UnicodeDecodeError as error:
            raise PiToolError("repository file is not UTF-8 text") from error
        lines = text.splitlines(keepends=True)
        selected = "".join(
            lines[start_line - 1 : start_line - 1 + maximum_lines]
        )
        return self._result(
            "read",
            {
                "path": relative,
                "sha256": hashlib.sha256(payload).hexdigest(),
                "byteCount": len(payload),
                "startLine": start_line,
                "returnedLines": len(
                    lines[start_line - 1 : start_line - 1 + maximum_lines]
                ),
                "totalLines": len(lines),
                "truncated": start_line - 1 + maximum_lines < len(lines),
                "text": selected,
            },
        )

    def _search(
        self, arguments: JsonObject, cancelled: threading.Event
    ) -> JsonObject:
        self._exact_arguments(
            arguments,
            {"query"},
            {"path", "caseSensitive", "maxResults"},
        )
        query = self._text(arguments, "query")
        if len(query) > self._limits.max_query_characters or "\x00" in query:
            raise PiToolError("repository search query is invalid")
        supplied_path = arguments.get("path", "")
        if type(supplied_path) is not str:
            raise PiToolError("repository search path is invalid")
        directory = self._relative_directory(supplied_path)
        if directory:
            self._require_readable(directory)
        case_sensitive = arguments.get("caseSensitive", True)
        if type(case_sensitive) is not bool:
            raise PiToolError("repository search mode is invalid")
        maximum_results = self._optional_integer(
            arguments,
            "maxResults",
            default=self._limits.default_search_results,
            minimum=1,
            maximum=self._limits.max_search_results,
        )
        needle = query if case_sensitive else query.casefold()
        results: list[JsonObject] = []
        searched_files = 0
        truncated = False
        for relative, payload in self._text_files(directory, cancelled):
            searched_files += 1
            if searched_files > self._limits.max_search_files:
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
                    0, column - self._limits.search_context_characters
                )
                results.append(
                    {
                        "path": relative,
                        "line": line_number,
                        "column": column + 1,
                        "textStartColumn": snippet_start + 1,
                        "text": line[
                            snippet_start : snippet_start
                            + self._limits.max_search_line_characters
                        ],
                    }
                )
                if len(results) >= maximum_results:
                    truncated = True
                    break
            if len(results) >= maximum_results:
                break
        return self._result(
            "search",
            {
                "query": query,
                "path": directory,
                "caseSensitive": case_sensitive,
                "searchedFiles": min(
                    searched_files, self._limits.max_search_files
                ),
                "results": results,
                "truncated": truncated,
            },
        )

    def _mutate(
        self,
        arguments: JsonObject,
        cancelled: threading.Event,
        *,
        exact_edit: bool,
    ) -> JsonObject:
        if exact_edit:
            self._exact_arguments(
                arguments,
                {"path", "expectedSha256", "oldText", "newText"},
            )
        else:
            self._exact_arguments(
                arguments,
                {"path", "content"},
                {"expectedSha256"},
            )
        relative = self._relative_file(self._text(arguments, "path"))
        self._require_writable(relative)
        expected = arguments.get("expectedSha256")
        if ("expectedSha256" in arguments and expected is None) or (
            expected is not None
            and (type(expected) is not str or not _SHA256.fullmatch(expected))
        ):
            raise PiToolError("repository source digest is invalid")
        if exact_edit and type(expected) is not str:
            raise PiToolError("repository exact edit requires a source digest")
        if exact_edit:
            old_text = arguments.get("oldText")
            new_text = arguments.get("newText")
            if (
                type(old_text) is not str
                or not old_text
                or type(new_text) is not str
            ):
                raise PiToolError("repository exact edit text is invalid")
        else:
            content = arguments.get("content")
            if type(content) is not str:
                raise PiToolError("repository file content is invalid")
        if not self._mutation_lock.acquire(blocking=False):
            raise PiToolError("repository mutation is busy")
        try:
            return self._mutate_locked(
                relative=relative,
                expected=cast(str | None, expected),
                arguments=arguments,
                cancelled=cancelled,
                exact_edit=exact_edit,
            )
        finally:
            self._mutation_lock.release()

    def _mutate_locked(
        self,
        *,
        relative: str,
        expected: str | None,
        arguments: JsonObject,
        cancelled: threading.Event,
        exact_edit: bool,
    ) -> JsonObject:
        parent, name, parent_path, parent_identity = self._open_parent(relative)
        temporary: str | None = None
        try:
            original: bytes | None
            mode: int
            identity: tuple[int, int] | None
            try:
                original, mode, identity = self._read_at(
                    parent,
                    name,
                    maximum=self._limits.max_file_bytes,
                )
            except FileNotFoundError:
                original, mode, identity = None, 0o644, None
            if original is None:
                if exact_edit or expected is not None:
                    raise PiToolError("repository file changed")
            else:
                digest = hashlib.sha256(original).hexdigest()
                if expected is None or digest != expected:
                    raise PiToolError("repository file changed")
            if exact_edit:
                assert original is not None
                try:
                    source_text = original.decode("utf-8", errors="strict")
                except UnicodeDecodeError as error:
                    raise PiToolError(
                        "repository file is not UTF-8 text"
                    ) from error
                old_text = cast(str, arguments["oldText"])
                if source_text.count(old_text) != 1:
                    raise PiToolError(
                        "repository exact edit match is not unique"
                    )
                candidate = source_text.replace(
                    old_text, cast(str, arguments["newText"]), 1
                ).encode("utf-8")
            else:
                candidate = cast(str, arguments["content"]).encode("utf-8")
            if len(candidate) > self._limits.max_write_bytes:
                raise PiToolError(
                    "repository write exceeds its configured limit"
                )
            self._check_cancelled(cancelled)
            temporary = self._temporary_at(parent, candidate, mode)
            self._require_directory_identity(
                parent, parent_path, parent_identity
            )
            self._require_file_state(
                parent,
                name,
                expected_identity=identity,
                expected_digest=(
                    hashlib.sha256(original).hexdigest()
                    if original is not None
                    else None
                ),
                maximum=self._limits.max_file_bytes,
            )
            self._check_cancelled(cancelled)
            try:
                if identity is None:
                    os.link(
                        temporary,
                        name,
                        src_dir_fd=parent,
                        dst_dir_fd=parent,
                        follow_symlinks=False,
                    )
                    os.unlink(temporary, dir_fd=parent)
                else:
                    os.replace(
                        temporary,
                        name,
                        src_dir_fd=parent,
                        dst_dir_fd=parent,
                    )
                temporary = None
                os.fsync(parent)
            except FileExistsError as error:
                raise PiToolError("repository file changed") from error
            except OSError as error:
                raise PiToolError(
                    "repository write outcome is uncertain"
                ) from error
            return self._result(
                "edit" if exact_edit else "write",
                {
                    "path": relative,
                    "created": original is None,
                    "sha256": hashlib.sha256(candidate).hexdigest(),
                    "byteCount": len(candidate),
                },
            )
        except PiToolError:
            raise
        except OSError as error:
            raise PiToolError("repository mutation failed") from error
        finally:
            if temporary is not None:
                try:
                    os.unlink(temporary, dir_fd=parent)
                except FileNotFoundError:
                    pass
            os.close(parent)

    def _git_status(
        self, arguments: JsonObject, cancelled: threading.Event
    ) -> JsonObject:
        self._exact_arguments(arguments, set())
        self._check_cancelled(cancelled)
        try:
            completed = self._git.run(
                self._workspace.git_scope_root,
                "status",
                "--porcelain=v1",
                "-z",
                "--untracked-files=all",
                "--no-renames",
                max_stdout_bytes=self._limits.max_git_bytes,
                max_stderr_bytes=self._limits.max_git_stderr_bytes,
            )
        except GitCommandError as error:
            raise PiToolError("repository Git status failed") from error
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
                parts = self._path_parts(path)
            except (GitCommandError, UnicodeError, PiToolError) as error:
                raise PiToolError("repository Git status is invalid") from error
            if self._is_sensitive(parts):
                hidden += 1
                continue
            entries.append({"path": "/".join(parts), "code": code})
            if len(entries) > self._limits.max_git_status_entries:
                raise PiToolError("repository Git status exceeds its limit")
        return self._result(
            "git-status",
            {"entries": entries, "hiddenSensitiveEntries": hidden},
        )

    def _git_diff(
        self, arguments: JsonObject, cancelled: threading.Event
    ) -> JsonObject:
        self._exact_arguments(arguments, {"paths"})
        raw_paths = arguments.get("paths")
        if (
            type(raw_paths) is not list
            or not raw_paths
            or len(raw_paths) > self._limits.max_git_diff_paths
        ):
            raise PiToolError("repository Git diff paths are invalid")
        paths: list[str] = []
        for raw in raw_paths:
            if type(raw) is not str:
                raise PiToolError("repository Git diff path is invalid")
            relative = self._relative_file(raw)
            self._require_readable(relative)
            self._require_diff_path(relative)
            paths.append(relative)
        self._check_cancelled(cancelled)
        try:
            completed = self._git.run(
                self._workspace.git_scope_root,
                "diff",
                "--no-ext-diff",
                "--no-textconv",
                "--no-color",
                "--no-renames",
                "--unified=3",
                "HEAD",
                "--",
                *paths,
                max_stdout_bytes=self._limits.max_git_bytes,
                max_stderr_bytes=self._limits.max_git_stderr_bytes,
            )
            diff = decode(completed.stdout, "Git diff")
        except GitCommandError as error:
            raise PiToolError("repository Git diff failed") from error
        for path in paths:
            self._require_diff_path(path)
        self._check_cancelled(cancelled)
        return self._result("git-diff", {"paths": paths, "diff": diff})

    def _text_files(
        self, directory: str, cancelled: threading.Event
    ) -> Iterator[tuple[str, bytes]]:
        parts = tuple(directory.split("/")) if directory else ()
        descriptor, path, identity = self._open_directory(parts)
        try:
            yield from self._walk_directory(
                descriptor,
                path,
                parts,
                identity,
                cancelled,
            )
        finally:
            os.close(descriptor)

    def _walk_directory(
        self,
        descriptor: int,
        path: Path,
        parts: tuple[str, ...],
        identity: tuple[int, int],
        cancelled: threading.Event,
    ) -> Iterator[tuple[str, bytes]]:
        self._check_cancelled(cancelled)
        self._require_directory_identity(descriptor, path, identity)
        try:
            names = sorted(os.listdir(descriptor))
        except OSError as error:
            raise PiToolError(
                "repository search directory is unavailable"
            ) from error
        for name in names:
            self._check_cancelled(cancelled)
            child_parts = (*parts, name)
            if self._is_sensitive(child_parts):
                continue
            try:
                metadata = os.stat(
                    name, dir_fd=descriptor, follow_symlinks=False
                )
            except OSError:
                continue
            if stat.S_ISDIR(metadata.st_mode):
                if name.lower() in self._limits.skip_directories:
                    continue
                try:
                    child = os.open(
                        name,
                        os.O_RDONLY
                        | getattr(os, "O_DIRECTORY", 0)
                        | getattr(os, "O_NOFOLLOW", 0),
                        dir_fd=descriptor,
                    )
                except OSError:
                    continue
                try:
                    opened = os.fstat(child)
                    child_identity = (opened.st_dev, opened.st_ino)
                    child_path = path / name
                    yield from self._walk_directory(
                        child,
                        child_path,
                        child_parts,
                        child_identity,
                        cancelled,
                    )
                finally:
                    os.close(child)
            elif stat.S_ISREG(metadata.st_mode):
                relative = "/".join(child_parts)
                try:
                    payload = self._read_at_bounded(
                        descriptor, name, self._limits.max_file_bytes
                    )
                except OSError, PiToolError:
                    continue
                yield relative, payload
        self._require_directory_identity(descriptor, path, identity)

    def _read_relative_bytes(
        self, relative: str, cancelled: threading.Event
    ) -> bytes:
        parent, name, parent_path, parent_identity = self._open_parent(relative)
        try:
            self._check_cancelled(cancelled)
            payload, _mode, file_identity = self._read_at(
                parent, name, maximum=self._limits.max_file_bytes
            )
            self._require_directory_identity(
                parent, parent_path, parent_identity
            )
            current = os.stat(name, dir_fd=parent, follow_symlinks=False)
            if (
                not stat.S_ISREG(current.st_mode)
                or (current.st_dev, current.st_ino) != file_identity
            ):
                raise PiToolError("repository file changed while reading")
            self._check_cancelled(cancelled)
            return payload
        except FileNotFoundError as error:
            raise PiToolError("repository file does not exist") from error
        except OSError as error:
            raise PiToolError("repository file is unavailable") from error
        finally:
            os.close(parent)

    def _open_parent(
        self, relative: str
    ) -> tuple[int, str, Path, tuple[int, int]]:
        parts = tuple(relative.split("/"))
        descriptor, path, identity = self._open_directory(parts[:-1])
        return descriptor, parts[-1], path, identity

    def _open_directory(
        self, parts: Sequence[str]
    ) -> tuple[int, Path, tuple[int, int]]:
        flags = (
            os.O_RDONLY
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
        )
        root = self._workspace.worktree.root
        try:
            descriptor = os.open(root, flags)
        except OSError as error:
            raise PiToolError("repository root is unavailable") from error
        path = root
        try:
            for part in parts:
                next_descriptor = os.open(part, flags, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = next_descriptor
                path = path / part
            metadata = os.fstat(descriptor)
            identity = (metadata.st_dev, metadata.st_ino)
            self._require_directory_identity(descriptor, path, identity)
            return descriptor, path, identity
        except OSError as error:
            os.close(descriptor)
            raise PiToolError("repository directory is unavailable") from error
        except BaseException:
            os.close(descriptor)
            raise

    @staticmethod
    def _read_at(
        directory: int,
        name: str,
        *,
        maximum: int | None = None,
    ) -> tuple[bytes, int, tuple[int, int]]:
        descriptor = os.open(
            name,
            os.O_RDONLY
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_NONBLOCK", 0),
            dir_fd=directory,
        )
        try:
            metadata = os.fstat(descriptor)
            if not stat.S_ISREG(metadata.st_mode):
                raise PiToolError("repository path is not a regular file")
            limit = maximum if maximum is not None else metadata.st_size
            with os.fdopen(descriptor, "rb", closefd=False) as stream:
                payload = stream.read(limit + 1)
            if maximum is not None and len(payload) > maximum:
                raise PiToolError(
                    "repository file exceeds its configured limit"
                )
            return (
                payload,
                stat.S_IMODE(metadata.st_mode),
                (metadata.st_dev, metadata.st_ino),
            )
        finally:
            os.close(descriptor)

    @staticmethod
    def _read_at_bounded(directory: int, name: str, maximum: int) -> bytes:
        payload, _mode, _identity = RepositoryPiToolApplication._read_at(
            directory, name, maximum=maximum
        )
        return payload

    def _temporary_at(self, directory: int, payload: bytes, mode: int) -> str:
        flags = (
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        )
        for _attempt in range(self._limits.temporary_file_attempts):
            name = f".projectkoios-{secrets.token_hex(16)}.tmp"
            try:
                descriptor = os.open(name, flags, mode, dir_fd=directory)
            except FileExistsError:
                continue
            try:
                os.fchmod(descriptor, mode)
                with os.fdopen(descriptor, "wb", closefd=False) as stream:
                    stream.write(payload)
                    stream.flush()
                os.fsync(descriptor)
                return name
            except BaseException:
                try:
                    os.unlink(name, dir_fd=directory)
                except FileNotFoundError:
                    pass
                raise
            finally:
                os.close(descriptor)
        raise PiToolError("repository temporary file could not be allocated")

    @staticmethod
    def _require_file_state(
        directory: int,
        name: str,
        *,
        expected_identity: tuple[int, int] | None,
        expected_digest: str | None,
        maximum: int,
    ) -> None:
        if expected_identity is None:
            try:
                os.stat(name, dir_fd=directory, follow_symlinks=False)
            except FileNotFoundError:
                return
            raise PiToolError("repository file changed")
        try:
            payload, _mode, identity = RepositoryPiToolApplication._read_at(
                directory,
                name,
                maximum=maximum,
            )
        except (FileNotFoundError, OSError) as error:
            raise PiToolError("repository file changed") from error
        if (
            identity != expected_identity
            or expected_digest is None
            or hashlib.sha256(payload).hexdigest() != expected_digest
        ):
            raise PiToolError("repository file changed")

    @staticmethod
    def _require_directory_identity(
        directory: int, path: Path, expected: tuple[int, int]
    ) -> None:
        try:
            opened = os.fstat(directory)
            current = path.lstat()
        except OSError as error:
            raise PiToolError("repository directory changed") from error
        if (
            not stat.S_ISDIR(opened.st_mode)
            or not stat.S_ISDIR(current.st_mode)
            or (opened.st_dev, opened.st_ino) != expected
            or (current.st_dev, current.st_ino) != expected
        ):
            raise PiToolError("repository directory changed")

    def _relative_file(self, value: str) -> str:
        parts = self._path_parts(value)
        if not parts:
            raise PiToolError("repository file path is invalid")
        return "/".join(parts)

    def _relative_directory(self, value: str) -> str:
        if value == "":
            return ""
        return "/".join(self._path_parts(value))

    def _path_parts(self, value: str) -> tuple[str, ...]:
        if (
            type(value) is not str
            or not value
            or len(value) > self._limits.max_path_characters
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

    def _require_readable(self, relative: str) -> None:
        if self._is_sensitive(tuple(relative.split("/"))):
            raise PiToolError("repository path is protected")

    def _require_diff_path(self, relative: str) -> None:
        parent, name, parent_path, parent_identity = self._open_parent(relative)
        try:
            try:
                metadata = os.stat(name, dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                return
            self._require_directory_identity(
                parent,
                parent_path,
                parent_identity,
            )
            if not stat.S_ISREG(metadata.st_mode):
                raise PiToolError("repository Git diff path is not a file")
        except OSError as error:
            raise PiToolError(
                "repository Git diff path is unavailable"
            ) from error
        finally:
            os.close(parent)

    def _require_writable(self, relative: str) -> None:
        parts = tuple(relative.split("/"))
        lowered = tuple(part.lower() for part in parts)
        self._require_readable(relative)
        if (
            lowered[-1] == "agents.md"
            or lowered[-1] in self._limits.protected_basenames
            or any(
                lowered[: len(prefix)] == prefix
                for prefix in self._limits.protected_prefixes
            )
        ):
            raise PiToolError("repository path is protected")
        configuration = tuple(
            part.lower()
            for part in self._workspace.task_configuration_path.relative_to(
                self._workspace.worktree.root
            ).parts
        )
        if lowered == configuration or lowered in self._limits.protected_paths:
            raise PiToolError("repository path is protected")

    def _is_sensitive(self, parts: Sequence[str]) -> bool:
        lowers = tuple(part.lower() for part in parts)
        if ".git" in lowers:
            return True
        name = lowers[-1] if lowers else ""
        return any(
            value in self._limits.sensitive_names
            or value.startswith(self._limits.sensitive_name_prefixes)
            for value in lowers
        ) or name.endswith(self._limits.sensitive_suffixes)

    def _result(self, action: str, data: Mapping[str, object]) -> JsonObject:
        value: JsonObject = {
            "schema": "projectkoios.control.pi-tool-result:1",
            "action": action,
            "data": dict(data),
        }
        text = json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        )
        if len(text) > self._limits.max_result_characters:
            raise PiToolError("Pi tool result exceeds its configured limit")
        return {
            "content": [{"type": "text", "text": text}],
            "details": value,
            "isError": False,
        }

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


class _RepositoryWriteLease:
    """Hold one disposable cross-process writable-agent lease per worktree."""

    def __init__(self, root: Path) -> None:
        digest = hashlib.sha256(str(root).encode("utf-8")).hexdigest()
        path = (
            Path(tempfile.gettempdir())
            / f"projectkoios-bootstrap-repository-tools-{digest}.lock"
        )
        flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
        try:
            descriptor = os.open(path, flags, 0o600)
            metadata = os.fstat(descriptor)
            if not stat.S_ISREG(metadata.st_mode):
                raise OSError("write lease is not a regular file")
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, OSError) as error:
            try:
                os.close(descriptor)
            except UnboundLocalError:
                pass
            raise PiToolError(
                "repository already has a writable agent"
            ) from error
        self._descriptor = descriptor
        self._closed = False

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            fcntl.flock(self._descriptor, fcntl.LOCK_UN)
        finally:
            os.close(self._descriptor)


__all__ = [
    "PiToolApplication",
    "PiToolError",
    "RepositoryPiToolApplication",
]
