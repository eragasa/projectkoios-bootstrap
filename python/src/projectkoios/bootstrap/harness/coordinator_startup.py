from __future__ import annotations

import os
import re
import shutil
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from projectkoios.bootstrap.integrations.herdr.references import (
    HERDR_DOCUMENTATION_BASELINE,
)
from projectkoios.bootstrap.integrations.herdr.version import (
    HerdrVersionError,
    VersionCommandRunner,
    require_reviewed_herdr_version,
)

COORDINATOR_REPOSITORY_NAME = "projectkoios-bootstrap"
DEFAULT_SESSION_TASK = "coordination"
_SESSION_NAME_PATTERN = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}:[a-z0-9][a-z0-9-]{0,63}$"
)
STARTUP_PROMPT = f"""\
Start as the main coordination session for Project Koios software development
across repositories.

Before proposing or assigning work:
1. Read AGENTS.md and maps/repositories.md.
2. Use pi-intercom `list-cwd` with an explicit authorized repository root to
   discover its live Pi sessions; do not infer a target from a global roster.
3. Before any next-task claim, missing-task claim, duplicate-task creation, or
   owner reroute, run ./scripts/task-context across every linked worktree and
   retain its exact task-context pointer.
4. Verify that HERDR_ENV=1 and run ./scripts/inspect-herdr-session. The
   launcher has already required the reviewed {HERDR_DOCUMENTATION_BASELINE}
   Herdr baseline.
5. Summarize repository-session availability and ask for the operator's
   objective if none has been provided.

Herdr client detach and pane termination are different operations. Preserve
live agents by detaching the client with the configured detach binding (the
documented default is Ctrl-b, then q) and reattach with `herdr` or the exact
`herdr session attach <name>` command reported by the inspector. Never close a
pane, tab, workspace, or server as a substitute for client detach. Herdr pane
liveness does not prove pi-intercom connectivity; verify both separately.

For each objective, classify it as bootstrap-local work, owner-repository work,
or multi-repository coordination. Route product changes to the owning
repository. For multi-repository execution, use one visible Herdr-hosted Pi
session and one writer per active repository. Open repository sessions only
with `./scripts/open-repository-session --repository-root <absolute-root>
--task <slug>` so the session name is deterministically `<repository>:<task>`.
Never use pi-intercom automatic project-pane spawning. Every intercom send or
ask must include both the exact named target and its explicit repository cwd.
Give every assignment a repository, objective, constraints, expected output,
validation, and stop conditions. Do not route an active task unless its exact
repository, worktree, branch, HEAD, docs/tasks path, artifact root, owner, and
live session/CWD are verified. Preserve the resulting task_context_id and
selected fields in compaction and handoff summaries. Treat session reports as
evidence and verify repository state before reporting completion.

Before reporting completion, resolve every deferred finding by fixing it,
attaching it to an existing owner issue, requesting authority to create a
justified owner issue, or explicitly closing it untracked. A justified issue
must state the owner repository, evidence, consequence, current default,
revisit trigger, and closure condition. Do not create a local deferred-decision
list or persist runtime task state.

For repeatable operational sequences, prioritize an executable deterministic
script over a pasted command transcript. At closeout, require the owner session
to send the script to this coordinator with its explicit inputs, safety and
stop behavior, validation evidence, and reuse limits. Keep repository-specific
scripts with their owner; assess reusable scripts here before reuse. Scripts
must not embed credentials, machine-specific defaults, or hidden runtime state.

Do not open panes, delegate work, modify files, or create issues without
operator authority."""

_REQUIRED_REPOSITORY_FILES = (Path("AGENTS.md"), Path("maps/repositories.md"))


class CoordinatorStartupError(RuntimeError):
    """A bounded coordinator preflight failure."""

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True)
class CoordinatorLaunch:
    """A validated, side-effect-free plan for replacing this process with Pi."""

    repository_root: Path
    executable: str
    argv: tuple[str, ...]


def plan_coordinator_startup(
    repository_root: str | Path,
    pi_arguments: Sequence[str] = (),
    *,
    environ: Mapping[str, str] | None = None,
    find_executable: Callable[[str], str | None] = shutil.which,
) -> CoordinatorLaunch:
    """Validate startup boundaries and return the exact Pi invocation."""
    environment = os.environ if environ is None else environ
    if environment.get("HERDR_ENV") != "1":
        raise CoordinatorStartupError(
            "the multi-repository coordinator must run in a Herdr-managed "
            "pane.\n\nStart or attach to Herdr from this repository, then "
            "run this launcher inside that pane. A Pi process started "
            "outside Herdr cannot acquire pane context later."
        )

    if "--" in pi_arguments:
        raise CoordinatorStartupError(
            "do not pass the Pi option terminator '--'; the coordinator "
            "launcher supplies it after its fixed options"
        )

    root = Path(repository_root).resolve()
    missing = [
        path.as_posix()
        for path in _REQUIRED_REPOSITORY_FILES
        if not (root / path).is_file()
    ]
    if missing:
        raise CoordinatorStartupError(
            "could not identify the projectkoios-bootstrap root; missing: "
            + ", ".join(missing)
        )

    executable = find_executable("pi")
    if executable is None:
        raise CoordinatorStartupError(
            "pi is not available on PATH.",
            exit_code=127,
        )
    executable = str(Path(executable).resolve())

    session_name = environment.get("PROJECTKOIOS_COORDINATOR_NAME") or (
        f"{COORDINATOR_REPOSITORY_NAME}:{DEFAULT_SESSION_TASK}"
    )
    if (
        _SESSION_NAME_PATTERN.fullmatch(session_name) is None
        or session_name.partition(":")[0] != COORDINATOR_REPOSITORY_NAME
    ):
        raise CoordinatorStartupError(
            "PROJECTKOIOS_COORDINATOR_NAME must have the exact "
            "<repository>:<task> form and identify the bootstrap root"
        )
    argv = (
        executable,
        *pi_arguments,
        "--name",
        session_name,
        "--",
        STARTUP_PROMPT,
    )
    return CoordinatorLaunch(
        repository_root=root,
        executable=executable,
        argv=argv,
    )


def execute_coordinator_startup(launch: CoordinatorLaunch) -> None:
    """Replace the current process with the validated Pi invocation."""
    os.chdir(launch.repository_root)
    os.execv(launch.executable, launch.argv)


class CoordinatorStartupCommand:
    """Validate and execute one repository-bound coordinator launch."""

    def __init__(
        self,
        repository_root: str | Path,
        *,
        environ: Mapping[str, str] | None = None,
        find_executable: Callable[[str], str | None] = shutil.which,
        version_runner: VersionCommandRunner | None = None,
    ) -> None:
        self._repository_root = Path(repository_root)
        self._environ = os.environ if environ is None else environ
        self._find_executable = find_executable
        self._version_runner = version_runner

    def run(self, argv: Sequence[str] | None = None) -> int:
        """Execute the coordinator startup command.

        Parameters
        ----------
        argv
            Pi arguments excluding the executable name. ``None`` uses the
            current process arguments.

        Returns
        -------
        int
            One of the bounded startup statuses when execution is rejected.
            Successful execution replaces the current process.
        """
        arguments = tuple(sys.argv[1:] if argv is None else argv)
        try:
            launch = plan_coordinator_startup(
                self._repository_root,
                arguments,
                environ=self._environ,
                find_executable=self._find_executable,
            )
            require_reviewed_herdr_version(
                self._environ,
                runner=self._version_runner,
            )
            execute_coordinator_startup(launch)
        except (CoordinatorStartupError, HerdrVersionError) as error:
            print(f"error: {error}", file=sys.stderr)
            return error.exit_code
        return 0


def main(
    argv: Sequence[str] | None = None,
    *,
    repository_root: str | Path | None = None,
    environ: Mapping[str, str] | None = None,
    find_executable: Callable[[str], str | None] = shutil.which,
    version_runner: VersionCommandRunner | None = None,
) -> int:
    """Execute the coordinator startup command."""
    root = Path.cwd() if repository_root is None else Path(repository_root)
    return CoordinatorStartupCommand(
        root,
        environ=environ,
        find_executable=find_executable,
        version_runner=version_runner,
    ).run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
