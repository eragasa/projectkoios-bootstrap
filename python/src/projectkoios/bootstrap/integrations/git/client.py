from __future__ import annotations

import os
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from projectkoios.bootstrap.adapters.base import Integration
from projectkoios.bootstrap.integrations.process import (
    BoundedProcessError,
    run_bounded_process,
)

_GIT_REDIRECTION_VARIABLES = frozenset(
    {
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_CEILING_DIRECTORIES",
        "GIT_COMMON_DIR",
        "GIT_CONFIG",
        "GIT_CONFIG_COUNT",
        "GIT_CONFIG_PARAMETERS",
        "GIT_CONFIG_SYSTEM",
        "GIT_DIFF_OPTS",
        "GIT_DISCOVERY_ACROSS_FILESYSTEM",
        "GIT_DIR",
        "GIT_EDITOR",
        "GIT_EXEC_PATH",
        "GIT_EXTERNAL_DIFF",
        "GIT_GLOB_PATHSPECS",
        "GIT_GRAFT_FILE",
        "GIT_ICASE_PATHSPECS",
        "GIT_INDEX_FILE",
        "GIT_LITERAL_PATHSPECS",
        "GIT_NAMESPACE",
        "GIT_NOGLOB_PATHSPECS",
        "GIT_OBJECT_DIRECTORY",
        "GIT_PAGER",
        "GIT_REPLACE_REF_BASE",
        "GIT_SEQUENCE_EDITOR",
        "GIT_SHALLOW_FILE",
        "GIT_TEMPLATE_DIR",
        "GIT_WORK_TREE",
    }
)
_GIT_CONFIG = (
    "-c",
    "color.ui=false",
    "-c",
    "core.fsmonitor=false",
    "-c",
    "core.pager=cat",
    "-c",
    "core.untrackedCache=false",
    "-c",
    "diff.ignoreSubmodules=none",
    "-c",
    "gc.auto=0",
    "-c",
    "maintenance.auto=false",
)


class GitCommandError(RuntimeError):
    """A bounded Git command could not produce accepted evidence."""


@dataclass(frozen=True)
class GitClient(Integration):
    """Execute bounded Git commands through the local Git application.

    Parameters
    ----------
    disable_optional_locks
        Whether commands disable Git optional locks for read-only inspection.
    preserve_global_config
        Whether commands retain the caller's global and system Git
        configuration.
    timeout_seconds
        Maximum duration of each Git process.

    Notes
    -----
    The integration removes repository-redirection and tracing variables from
    the child environment. It never selects a repository or grants mutation
    authority on behalf of its caller.
    """

    disable_optional_locks: bool
    preserve_global_config: bool
    timeout_seconds: int = 30

    def __post_init__(self) -> None:
        """Validate the process timeout.

        Raises
        ------
        GitCommandError
            If the configured timeout is not positive.
        """
        if self.timeout_seconds <= 0:
            raise GitCommandError("Git command timeout must be positive")

    def run(
        self,
        repository: str | Path | None,
        *arguments: str,
        allowed: Iterable[int] = (0,),
        environment: Mapping[str, str] | None = None,
        configuration: Mapping[str, str] | None = None,
        input_bytes: bytes | None = None,
        max_stdout_bytes: int | None = None,
        max_stderr_bytes: int | None = None,
    ) -> subprocess.CompletedProcess[bytes]:
        """Run one Git command with bounded environment and exit statuses.

        Parameters
        ----------
        repository
            Worktree used with ``git -C``, or ``None`` for a command that does
            not require a repository.
        *arguments
            Git subcommand and arguments.
        allowed
            Accepted process exit statuses.
        environment
            Source environment to sanitize instead of the current process
            environment.
        configuration
            Per-command Git configuration values supplied with ``-c``.
        input_bytes
            Optional bytes delivered to the command's standard input.
        max_stdout_bytes
            Optional execution-time standard-output limit. When supplied,
            ``max_stderr_bytes`` is also required and input is unsupported.
        max_stderr_bytes
            Optional execution-time standard-error limit.

        Returns
        -------
        subprocess.CompletedProcess[bytes]
            Captured Git process result with an accepted exit status.

        Raises
        ------
        GitCommandError
            If Git cannot run, exceeds the timeout, or returns an unaccepted
            exit status.
        """
        command = ["git", *_GIT_CONFIG]
        for key, value in (configuration or {}).items():
            command.extend(("-c", f"{key}={value}"))
        if repository is not None:
            command.extend(("-C", os.fspath(repository)))
        command.extend(arguments)
        accepted = frozenset(allowed)
        bounded = max_stdout_bytes is not None or max_stderr_bytes is not None
        if bounded and (
            max_stdout_bytes is None
            or max_stderr_bytes is None
            or input_bytes is not None
        ):
            raise GitCommandError(
                "bounded Git capture requires both output limits and no input"
            )
        try:
            if bounded:
                assert max_stdout_bytes is not None
                assert max_stderr_bytes is not None
                result = run_bounded_process(
                    command,
                    environment=self.environment(environment),
                    timeout_seconds=self.timeout_seconds,
                    max_stdout_bytes=max_stdout_bytes,
                    max_stderr_bytes=max_stderr_bytes,
                )
            else:
                result = subprocess.run(
                    command,
                    input=input_bytes,
                    stdin=(subprocess.DEVNULL if input_bytes is None else None),
                    capture_output=True,
                    check=False,
                    env=self.environment(environment),
                    timeout=self.timeout_seconds,
                )
        except (
            BoundedProcessError,
            OSError,
            subprocess.TimeoutExpired,
            ValueError,
        ) as error:
            raise GitCommandError(
                f"Git command could not complete: {_operation(arguments)}"
            ) from error
        if result.returncode not in accepted:
            raise GitCommandError(
                "Git command failed "
                f"({_operation(arguments)}, exit {result.returncode})"
            )
        return result

    def environment(
        self,
        supplied: Mapping[str, str] | None = None,
    ) -> dict[str, str]:
        """Return the sanitized environment for a Git process.

        Parameters
        ----------
        supplied
            Environment to sanitize, or ``None`` to use the current process
            environment.

        Returns
        -------
        dict[str, str]
            Independent environment mapping with repository redirection,
            tracing, prompting, and lazy fetching disabled as configured.
        """
        source = os.environ if supplied is None else supplied
        result = {
            key: value
            for key, value in source.items()
            if key not in _GIT_REDIRECTION_VARIABLES
            and not key.startswith(
                ("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_", "GIT_TRACE")
            )
        }
        result.update(
            {
                "GIT_ATTR_NOSYSTEM": "1",
                "GIT_LITERAL_PATHSPECS": "1",
                "GIT_NO_LAZY_FETCH": "1",
                "GIT_PAGER": "cat",
                "GIT_TERMINAL_PROMPT": "0",
                "LANG": "C",
                "LC_ALL": "C",
                "PAGER": "cat",
            }
        )
        if self.disable_optional_locks:
            result["GIT_OPTIONAL_LOCKS"] = "0"
        else:
            result.pop("GIT_OPTIONAL_LOCKS", None)
        if not self.preserve_global_config:
            result.update(
                {
                    "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_CONFIG_NOSYSTEM": "1",
                }
            )
        return result


def decode(payload: bytes, label: str = "Git output") -> str:
    try:
        return payload.decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        raise GitCommandError(f"{label} is not UTF-8") from error


def one_line(
    result: subprocess.CompletedProcess[bytes],
    label: str = "Git output",
) -> str:
    return decode(result.stdout.rstrip(b"\n"), label)


def _operation(arguments: Sequence[str]) -> str:
    return " ".join(arguments[:2]) or "<none>"
