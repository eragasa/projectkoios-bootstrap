"""Bounded argv-only child-process execution."""

from __future__ import annotations

import errno
import os
import signal
import subprocess
import threading
import time
from collections.abc import Mapping, Sequence
from typing import BinaryIO

_READ_CHUNK_BYTES = 16 * 1024
_TERMINATION_GRACE_SECONDS = 0.5


class BoundedProcessError(RuntimeError):
    """Report spawn, timeout, lifecycle, or output-limit failure."""


def run_bounded_process(
    arguments: Sequence[str],
    *,
    environment: Mapping[str, str],
    timeout_seconds: float,
    max_stdout_bytes: int,
    max_stderr_bytes: int,
) -> subprocess.CompletedProcess[bytes]:
    """Run one noninteractive command with bounded output and descendants."""
    if not arguments or any(
        type(value) is not str or not value for value in arguments
    ):
        raise ValueError("process arguments must be nonempty strings")
    if timeout_seconds <= 0:
        raise ValueError("process timeout must be positive")
    if max_stdout_bytes <= 0 or max_stderr_bytes <= 0:
        raise ValueError("process output limits must be positive")
    try:
        process = subprocess.Popen(  # noqa: S603
            tuple(arguments),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=dict(environment),
            start_new_session=True,
        )
    except OSError as error:
        raise BoundedProcessError("process could not start") from error
    if process.stdout is None or process.stderr is None:
        _signal_process_group(process.pid, force=True)
        raise BoundedProcessError("process pipes are unavailable")

    process_group = process.pid
    stdout = bytearray()
    stderr = bytearray()
    overflow = threading.Event()
    overflow_stream: list[str] = []
    overflow_lock = threading.Lock()

    def drain(
        stream: BinaryIO,
        retained: bytearray,
        limit: int,
        label: str,
    ) -> None:
        try:
            while True:
                chunk = stream.read(_READ_CHUNK_BYTES)
                if not chunk:
                    return
                remaining = limit + 1 - len(retained)
                if remaining > 0:
                    retained.extend(chunk[:remaining])
                if len(retained) > limit:
                    with overflow_lock:
                        if not overflow_stream:
                            overflow_stream.append(label)
                    overflow.set()
                    return
        except (OSError, BoundedProcessError):
            return

    stdout_reader = threading.Thread(
        target=drain,
        args=(process.stdout, stdout, max_stdout_bytes, "stdout"),
        daemon=True,
    )
    stderr_reader = threading.Thread(
        target=drain,
        args=(process.stderr, stderr, max_stderr_bytes, "stderr"),
        daemon=True,
    )
    readers = (stdout_reader, stderr_reader)
    for reader in readers:
        reader.start()

    deadline = time.monotonic() + timeout_seconds
    failure: str | None = None
    while True:
        leader_exited = process.poll() is not None
        readers_alive = any(reader.is_alive() for reader in readers)
        if overflow.is_set():
            label = overflow_stream[0] if overflow_stream else "output"
            failure = f"process {label} exceeded its limit"
            break
        if leader_exited and _process_group_exists(process_group):
            failure = "process descendants outlived their leader"
            break
        if leader_exited and not readers_alive:
            break
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            failure = "process timed out"
            break
        overflow.wait(timeout=min(0.05, remaining))

    if failure is not None:
        _terminate_process_group(process, process_group, readers)
        raise BoundedProcessError(failure)

    for reader in readers:
        reader.join(timeout=_TERMINATION_GRACE_SECONDS)
    if any(reader.is_alive() for reader in readers):
        _terminate_process_group(process, process_group, readers)
        raise BoundedProcessError("process output readers did not stop")
    return subprocess.CompletedProcess(
        args=tuple(arguments),
        returncode=process.returncode,
        stdout=bytes(stdout),
        stderr=bytes(stderr),
    )


def _terminate_process_group(
    process: subprocess.Popen[bytes],
    process_group: int,
    readers: tuple[threading.Thread, threading.Thread],
) -> None:
    _signal_process_group(process_group, force=False)
    _wait_for_leader(process)
    for reader in readers:
        reader.join(timeout=_TERMINATION_GRACE_SECONDS)
    if _process_group_exists(process_group) or any(
        reader.is_alive() for reader in readers
    ):
        _signal_process_group(process_group, force=True)
        _wait_for_leader(process)
        for stream in (process.stdout, process.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
        for reader in readers:
            reader.join(timeout=_TERMINATION_GRACE_SECONDS)
    if any(reader.is_alive() for reader in readers):
        raise BoundedProcessError("process output readers could not be stopped")


def _wait_for_leader(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    try:
        process.wait(timeout=_TERMINATION_GRACE_SECONDS)
    except subprocess.TimeoutExpired:
        return


def _process_group_exists(process_group: int) -> bool:
    try:
        os.killpg(process_group, 0)
    except OSError as error:
        if error.errno == errno.ESRCH:
            return False
        if error.errno == errno.EPERM:
            return True
        raise BoundedProcessError(
            "process group could not be inspected"
        ) from error
    return True


def _signal_process_group(process_group: int, *, force: bool) -> None:
    signum = signal.SIGKILL if force else signal.SIGTERM
    try:
        os.killpg(process_group, signum)
    except OSError as error:
        if error.errno != errno.ESRCH:
            raise BoundedProcessError(
                "process group could not be terminated"
            ) from error


__all__ = ["BoundedProcessError", "run_bounded_process"]
