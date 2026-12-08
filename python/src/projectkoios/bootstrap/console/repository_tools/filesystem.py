"""Descriptor-relative contained filesystem access for repository tools."""

from __future__ import annotations

import hashlib
import os
import secrets
import stat
import threading
from collections.abc import Iterator, Sequence
from pathlib import Path

from projectkoios.bootstrap.console.config import (
    RepositoryFilesystemConfiguration,
)
from projectkoios.bootstrap.console.repository_tools.base import PiToolError
from projectkoios.bootstrap.console.repository_tools.path_policy import (
    RepositoryPathPolicy,
)
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext


class RepositoryFilesystem:
    """Perform bounded no-follow operations beneath one canonical worktree."""

    def __init__(
        self,
        configuration: RepositoryFilesystemConfiguration,
        *,
        workspace: RepositoryWorkspaceContext,
        path_policy: RepositoryPathPolicy,
    ) -> None:
        if not isinstance(configuration, RepositoryFilesystemConfiguration):
            raise TypeError(
                "configuration must be RepositoryFilesystemConfiguration"
            )
        self._configuration = configuration
        self._workspace = workspace
        self._path_policy = path_policy

    @property
    def max_file_bytes(self) -> int:
        """Return the configured maximum for one existing file."""
        return self._configuration.max_file_bytes

    def text_files(
        self, directory: str, cancelled: threading.Event
    ) -> Iterator[tuple[str, bytes]]:
        parts = tuple(directory.split("/")) if directory else ()
        descriptor, path, identity = self.open_directory(parts)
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

    def read_relative_bytes(
        self, relative: str, cancelled: threading.Event
    ) -> bytes:
        parent, name, parent_path, parent_identity = self.open_parent(relative)
        try:
            self._check_cancelled(cancelled)
            payload, _mode, file_identity = self.read_at(
                parent,
                name,
                maximum=self._configuration.max_file_bytes,
            )
            self.require_directory_identity(
                parent,
                parent_path,
                parent_identity,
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

    def open_parent(
        self, relative: str
    ) -> tuple[int, str, Path, tuple[int, int]]:
        parts = tuple(relative.split("/"))
        descriptor, path, identity = self.open_directory(parts[:-1])
        return descriptor, parts[-1], path, identity

    def open_directory(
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
            self.require_directory_identity(descriptor, path, identity)
            return descriptor, path, identity
        except OSError as error:
            os.close(descriptor)
            raise PiToolError("repository directory is unavailable") from error
        except BaseException:
            os.close(descriptor)
            raise

    @staticmethod
    def read_at(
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

    def temporary_at(self, directory: int, payload: bytes, mode: int) -> str:
        flags = (
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        )
        for _attempt in range(self._configuration.temporary_file_attempts):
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

    def require_file_state(
        self,
        directory: int,
        name: str,
        *,
        expected_identity: tuple[int, int] | None,
        expected_digest: str | None,
    ) -> None:
        if expected_identity is None:
            try:
                os.stat(name, dir_fd=directory, follow_symlinks=False)
            except FileNotFoundError:
                return
            raise PiToolError("repository file changed")
        try:
            payload, _mode, identity = self.read_at(
                directory,
                name,
                maximum=self._configuration.max_file_bytes,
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
    def require_directory_identity(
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

    def require_diff_path(self, relative: str) -> None:
        parent, name, parent_path, parent_identity = self.open_parent(relative)
        try:
            try:
                metadata = os.stat(name, dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                return
            self.require_directory_identity(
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

    def _walk_directory(
        self,
        descriptor: int,
        path: Path,
        parts: tuple[str, ...],
        identity: tuple[int, int],
        cancelled: threading.Event,
    ) -> Iterator[tuple[str, bytes]]:
        self._check_cancelled(cancelled)
        self.require_directory_identity(descriptor, path, identity)
        try:
            names = sorted(os.listdir(descriptor))
        except OSError as error:
            raise PiToolError(
                "repository search directory is unavailable"
            ) from error
        for name in names:
            self._check_cancelled(cancelled)
            child_parts = (*parts, name)
            if self._path_policy.is_sensitive(child_parts):
                continue
            try:
                metadata = os.stat(
                    name,
                    dir_fd=descriptor,
                    follow_symlinks=False,
                )
            except OSError:
                continue
            if stat.S_ISDIR(metadata.st_mode):
                if name.lower() in tuple(
                    item.lower()
                    for item in self._configuration.skip_directories
                ):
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
                    payload, _mode, _identity = self.read_at(
                        descriptor,
                        name,
                        maximum=self._configuration.max_file_bytes,
                    )
                except OSError, PiToolError:
                    continue
                yield relative, payload
        self.require_directory_identity(descriptor, path, identity)

    @staticmethod
    def _check_cancelled(cancelled: threading.Event) -> None:
        if cancelled.is_set():
            raise PiToolError("Pi tool callback was cancelled")


__all__ = ["RepositoryFilesystem"]
