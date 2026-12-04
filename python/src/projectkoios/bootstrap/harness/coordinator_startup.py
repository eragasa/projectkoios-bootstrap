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
_REQUIRED_REPOSITORY_FILES = (Path("AGENTS.md"), Path("maps/repositories.md"))


class CoordinatorStartupError(RuntimeError):
    """A bounded coordinator preflight failure."""

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True)
class CoordinatorStartupPrompt:
    """Render the bounded policy injected into a coordinator Pi session.

    Parameters
    ----------
    herdr_baseline
        Reviewed Herdr version described by the startup preflight.
    """

    herdr_baseline: str

    def render(self) -> str:
        """Return the deterministic coordinator startup prompt."""
        return f"""\
Start the main Project Koios multi-repository coordinator.

Startup checks:
1. Read AGENTS.md and maps/repositories.md; follow their tracked policy.
2. Confirm HERDR_ENV=1 and run ./scripts/inspect-herdr-session. The launcher
   already required the reviewed {self.herdr_baseline} Herdr baseline.
3. Verify Herdr pane evidence and pi-intercom connectivity independently. List
   sessions only with `list-cwd` and an explicit authorized repository root.
4. Before a next-task or missing-task claim, duplicate-task creation, or owner
   reroute, run ./scripts/task-context across the owner's linked worktrees and
   retain its exact task-context pointer.
5. Classify the objective as bootstrap-local, owner-repository, or
   multi-repository work; ask for the objective if none was provided.

Safety:
- Detach the Herdr client only with its configured detach binding; never close a
  pane, tab, workspace, or server as a substitute. Use the inspector's exact
  attach command to reconnect.
- Route product changes to their owner. Multi-repository execution uses one
  visible Herdr-hosted Pi session and one writer per active repository.
- Open repository sessions only with ./scripts/open-repository-session. Never
  use intercom automatic pane spawning. Every send or ask names the exact
  `<repository>:<task>` target and its explicit repository cwd.
- Obtain operator authority before opening panes, delegating, modifying files,
  or creating issues. Verify repository state before reporting completion."""


@dataclass(frozen=True)
class CoordinatorLaunch:
    """A validated plan for replacing the current process with Pi.

    Parameters
    ----------
    repository_root
        Canonical Bootstrap worktree used as Pi's working directory.
    executable
        Absolute Pi executable path.
    argv
        Complete Pi argument vector including the startup prompt.
    """

    repository_root: Path
    executable: str
    argv: tuple[str, ...]

    def execute(self) -> None:
        """Change to the worktree and replace the process with Pi."""
        os.chdir(self.repository_root)
        os.execv(self.executable, self.argv)


class CoordinatorStartupCommand:
    """Validate and execute one repository-bound coordinator launch."""

    def __init__(
        self,
        repository_root: str | Path,
        *,
        environ: Mapping[str, str] | None = None,
        find_executable: Callable[[str], str | None] = shutil.which,
        version_runner: VersionCommandRunner | None = None,
        prompt: CoordinatorStartupPrompt | None = None,
    ) -> None:
        self._repository_root = Path(repository_root)
        self._environ = os.environ if environ is None else environ
        self._find_executable = find_executable
        self._version_runner = version_runner
        self._prompt = prompt or CoordinatorStartupPrompt(
            HERDR_DOCUMENTATION_BASELINE
        )

    def plan(
        self,
        pi_arguments: Sequence[str] = (),
    ) -> CoordinatorLaunch:
        """Validate startup boundaries and build the exact Pi invocation.

        Parameters
        ----------
        pi_arguments
            Explicit Pi arguments placed before the fixed session identity.

        Returns
        -------
        CoordinatorLaunch
            Canonical worktree, executable, and complete argument vector.

        Raises
        ------
        CoordinatorStartupError
            If the environment, repository, executable, or session identity is
            invalid.
        """
        if self._environ.get("HERDR_ENV") != "1":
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

        root = self._repository_root.resolve()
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

        executable = self._find_executable("pi")
        if executable is None:
            raise CoordinatorStartupError(
                "pi is not available on PATH.",
                exit_code=127,
            )
        executable = str(Path(executable).resolve())

        session_name = (
            self._environ.get("PROJECTKOIOS_COORDINATOR_NAME")
            or f"{COORDINATOR_REPOSITORY_NAME}:{DEFAULT_SESSION_TASK}"
        )
        if (
            _SESSION_NAME_PATTERN.fullmatch(session_name) is None
            or session_name.partition(":")[0] != COORDINATOR_REPOSITORY_NAME
        ):
            raise CoordinatorStartupError(
                "PROJECTKOIOS_COORDINATOR_NAME must have the exact "
                "<repository>:<task> form and identify the bootstrap root"
            )

        return CoordinatorLaunch(
            repository_root=root,
            executable=executable,
            argv=(
                executable,
                *pi_arguments,
                "--name",
                session_name,
                "--",
                self._prompt.render(),
            ),
        )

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
            launch = self.plan(arguments)
            require_reviewed_herdr_version(
                self._environ,
                runner=self._version_runner,
            )
            launch.execute()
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
