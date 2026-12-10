"""Disposable one-writer lease for repository mutation tools."""

from __future__ import annotations

import fcntl
import hashlib
import os
import stat
import tempfile
from pathlib import Path

from projectkoios.bootstrap.console.repository_tools.base import PiToolError


class RepositoryWriteLease:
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
        """Release the lease idempotently."""
        if self._closed:
            return
        self._closed = True
        try:
            fcntl.flock(self._descriptor, fcntl.LOCK_UN)
        finally:
            os.close(self._descriptor)


__all__ = ["RepositoryWriteLease"]
