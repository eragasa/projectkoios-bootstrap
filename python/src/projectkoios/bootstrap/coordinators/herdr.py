"""Start the Project Koios coordinator inside a reviewed Herdr session."""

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
from projectkoios.bootstrap.integrations.herdr.session.continuity import (
    CommandRunner,
    HerdrIntegration,
    HerdrIntegrationError,
)

COORDINATOR_REPOSITORY_NAME = "projectkoios-bootstrap"
DEFAULT_SESSION_TASK = "coordination"
_REQUIRED_REPOSITORY_FILES = (Path("AGENTS.md"), Path("maps/repositories.md"))
_SESSION_NAME_PATTERN = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}:[a-z0-9][a-z0-9-]{0,63}$"
)


class HerdrCoordinatorError(RuntimeError):
    """A bounded Project Koios coordinator startup failure.

    Parameters
    ----------
    message
        Failure description shown to the operator.
    exit_code
        Process exit code returned by the module entry point.
    """

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True, slots=True)
class HerdrCoordinatorPlan:
    """A validated Pi invocation for one Herdr-hosted coordinator.

    Parameters
    ----------
    repository_root
        Canonical Bootstrap worktree used as Pi's working directory.
    pi_executable
        Absolute Pi executable path.
    argv
        Complete Pi argument vector including the startup prompt.
    """

    repository_root: Path
    pi_executable: Path
    argv: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class HerdrCoordinator:
    """Plan and start the Project Koios coordinator hosted by Herdr.

    Parameters
    ----------
    repository_root
        Canonical Bootstrap worktree containing the coordination policy.
    herdr
        Validated external Herdr application integration.
    pi_executable
        Absolute Pi executable used for process replacement.
    session_name
        Exact Bootstrap ``<repository>:<task>`` Pi session identity.
    """

    repository_root: Path
    herdr: HerdrIntegration
    pi_executable: Path
    session_name: str

    def __post_init__(self) -> None:
        """Validate direct construction against coordinator requirements."""
        self._validate_repository_root(self.repository_root)
        if not self.pi_executable.is_absolute():
            raise HerdrCoordinatorError("Pi executable path must be absolute")
        if (
            _SESSION_NAME_PATTERN.fullmatch(self.session_name) is None
            or self.session_name.partition(":")[0]
            != COORDINATOR_REPOSITORY_NAME
        ):
            raise HerdrCoordinatorError(
                "PROJECTKOIOS_COORDINATOR_NAME must have the exact "
                "<repository>:<task> form and identify the bootstrap root"
            )

    @classmethod
    def from_environment(
        cls,
        repository_root: str | Path,
        *,
        environ: Mapping[str, str] | None = None,
        find_executable: Callable[[str], str | None] = shutil.which,
        herdr_runner: CommandRunner | None = None,
    ) -> HerdrCoordinator:
        """Construct a coordinator from the current Herdr environment.

        Parameters
        ----------
        repository_root
            Expected Bootstrap worktree root.
        environ
            Herdr and coordinator environment. The process environment is used
            when omitted.
        find_executable
            Resolver for the Pi executable.
        herdr_runner
            Optional Herdr command runner used by tests.

        Returns
        -------
        HerdrCoordinator
            Coordinator with canonical repository and executable identities.

        Raises
        ------
        HerdrCoordinatorError
            If repository or Pi executable evidence is invalid.
        HerdrIntegrationError
            If the inherited Herdr context is invalid.
        """
        root = Path(repository_root).resolve()
        cls._validate_repository_root(root)
        environment = os.environ if environ is None else environ
        herdr = HerdrIntegration.from_environment(
            environ=environment,
            runner=herdr_runner,
        )
        raw_pi_executable = find_executable("pi")
        if raw_pi_executable is None:
            raise HerdrCoordinatorError(
                "pi is not available on PATH.",
                exit_code=127,
            )
        return cls(
            repository_root=root,
            herdr=herdr,
            pi_executable=Path(raw_pi_executable).resolve(),
            session_name=environment.get("PROJECTKOIOS_COORDINATOR_NAME")
            or f"{COORDINATOR_REPOSITORY_NAME}:{DEFAULT_SESSION_TASK}",
        )

    def startup_prompt(self) -> str:
        """Return the bounded policy injected into the coordinator session.

        Returns
        -------
        str
            Deterministic startup checks and critical safety boundaries.
        """
        return f"""\
Start the main Project Koios multi-repository coordinator.

Startup checks:
1. Read AGENTS.md and maps/repositories.md; follow their tracked policy.
2. Run ./scripts/inspect-herdr-session. Startup already required the reviewed
   {HERDR_DOCUMENTATION_BASELINE} Herdr baseline.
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

    def plan(
        self,
        pi_arguments: Sequence[str] = (),
    ) -> HerdrCoordinatorPlan:
        """Build the exact Pi invocation without replacing the process.

        Parameters
        ----------
        pi_arguments
            Explicit Pi arguments placed before the fixed session identity.

        Returns
        -------
        HerdrCoordinatorPlan
            Canonical worktree, Pi executable, and complete argument vector.

        Raises
        ------
        HerdrCoordinatorError
            If the arguments contain a caller-provided option terminator.
        """
        if "--" in pi_arguments:
            raise HerdrCoordinatorError(
                "do not pass the Pi option terminator '--'; the coordinator "
                "launcher supplies it after its fixed options"
            )
        executable = str(self.pi_executable)
        return HerdrCoordinatorPlan(
            repository_root=self.repository_root,
            pi_executable=self.pi_executable,
            argv=(
                executable,
                *pi_arguments,
                "--name",
                self.session_name,
                "--",
                self.startup_prompt(),
            ),
        )

    def start(self, pi_arguments: Sequence[str] = ()) -> None:
        """Require reviewed Herdr evidence and replace the process with Pi.

        Parameters
        ----------
        pi_arguments
            Explicit Pi arguments placed before the fixed session identity.

        Raises
        ------
        HerdrCoordinatorError
            If invocation planning fails.
        HerdrIntegrationError
            If Herdr execution or version evidence fails.
        OSError
            If changing directory or replacing the process fails.
        """
        plan = self.plan(pi_arguments)
        self.herdr.require_reviewed_version()
        os.chdir(plan.repository_root)
        os.execv(str(plan.pi_executable), plan.argv)

    @staticmethod
    def _validate_repository_root(repository_root: Path) -> None:
        if not repository_root.is_absolute():
            raise HerdrCoordinatorError(
                "coordinator repository root must be absolute"
            )
        missing = [
            path.as_posix()
            for path in _REQUIRED_REPOSITORY_FILES
            if not (repository_root / path).is_file()
        ]
        if missing:
            raise HerdrCoordinatorError(
                "could not identify the projectkoios-bootstrap root; missing: "
                + ", ".join(missing)
            )


def main(
    argv: Sequence[str] | None = None,
    *,
    repository_root: str | Path | None = None,
    environ: Mapping[str, str] | None = None,
    find_executable: Callable[[str], str | None] = shutil.which,
    herdr_runner: CommandRunner | None = None,
) -> int:
    """Start the Herdr-hosted Project Koios coordinator.

    Parameters
    ----------
    argv
        Pi arguments, excluding the module name. Process arguments are used
        when omitted.
    repository_root
        Bootstrap worktree root. The current directory is used when omitted.
    environ
        Herdr and coordinator environment. The process environment is used
        when omitted.
    find_executable
        Resolver for the Pi executable.
    herdr_runner
        Optional Herdr command runner used by tests.

    Returns
    -------
    int
        Zero only if a substituted ``execv`` returns; otherwise a bounded
        domain-error status. Successful real execution replaces the process.
    """
    arguments = tuple(sys.argv[1:] if argv is None else argv)
    root = Path.cwd() if repository_root is None else Path(repository_root)
    try:
        coordinator = HerdrCoordinator.from_environment(
            root,
            environ=environ,
            find_executable=find_executable,
            herdr_runner=herdr_runner,
        )
        coordinator.start(arguments)
    except (HerdrCoordinatorError, HerdrIntegrationError) as error:
        print(f"error: {error}", file=sys.stderr)
        return error.exit_code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
