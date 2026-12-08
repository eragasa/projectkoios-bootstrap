"""Digest-guarded atomic repository mutation service."""

from __future__ import annotations

import hashlib
import os
import re
import threading
from typing import cast

from projectkoios.bootstrap.console.config import (
    RepositoryMutationConfiguration,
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

_SHA256 = re.compile(r"^[0-9a-f]{64}$", re.ASCII)


class RepositoryMutationService:
    """Apply one serialized descriptor-relative edit or write transaction."""

    def __init__(
        self,
        configuration: RepositoryMutationConfiguration,
        *,
        filesystem: RepositoryFilesystem,
        path_policy: RepositoryPathPolicy,
        results: PiToolResultEncoder,
    ) -> None:
        if not isinstance(configuration, RepositoryMutationConfiguration):
            raise TypeError(
                "configuration must be RepositoryMutationConfiguration"
            )
        self._configuration = configuration
        self._filesystem = filesystem
        self._path_policy = path_policy
        self._results = results
        self._lock = threading.Lock()

    def mutate(
        self,
        arguments: JsonObject,
        cancelled: threading.Event,
        *,
        exact_edit: bool,
    ) -> JsonObject:
        relative = self._path_policy.relative_file(
            self._text(arguments, "path")
        )
        self._path_policy.require_writable(relative)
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
        elif type(arguments.get("content")) is not str:
            raise PiToolError("repository file content is invalid")
        if not self._lock.acquire(blocking=False):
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
            self._lock.release()

    def _mutate_locked(
        self,
        *,
        relative: str,
        expected: str | None,
        arguments: JsonObject,
        cancelled: threading.Event,
        exact_edit: bool,
    ) -> JsonObject:
        parent, name, parent_path, parent_identity = (
            self._filesystem.open_parent(relative)
        )
        temporary: str | None = None
        try:
            original: bytes | None
            mode: int
            identity: tuple[int, int] | None
            try:
                original, mode, identity = self._filesystem.read_at(
                    parent,
                    name,
                    maximum=self._filesystem.max_file_bytes,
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
                    old_text,
                    cast(str, arguments["newText"]),
                    1,
                ).encode("utf-8")
            else:
                candidate = cast(str, arguments["content"]).encode("utf-8")
            if len(candidate) > self._configuration.max_write_bytes:
                raise PiToolError(
                    "repository write exceeds its configured limit"
                )
            result = self._results.encode(
                "edit" if exact_edit else "write",
                {
                    "path": relative,
                    "created": original is None,
                    "sha256": hashlib.sha256(candidate).hexdigest(),
                    "byteCount": len(candidate),
                },
            )
            self._check_cancelled(cancelled)
            temporary = self._filesystem.temporary_at(
                parent,
                candidate,
                mode,
            )
            self._filesystem.require_directory_identity(
                parent,
                parent_path,
                parent_identity,
            )
            self._filesystem.require_file_state(
                parent,
                name,
                expected_identity=identity,
                expected_digest=(
                    hashlib.sha256(original).hexdigest()
                    if original is not None
                    else None
                ),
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
            return result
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

    @staticmethod
    def _text(arguments: JsonObject, name: str) -> str:
        value = arguments.get(name)
        if type(value) is not str or not value:
            raise PiToolError("Pi tool arguments are invalid")
        return value

    @staticmethod
    def _check_cancelled(cancelled: threading.Event) -> None:
        if cancelled.is_set():
            raise PiToolError("Pi tool callback was cancelled")


__all__ = ["RepositoryMutationService"]
