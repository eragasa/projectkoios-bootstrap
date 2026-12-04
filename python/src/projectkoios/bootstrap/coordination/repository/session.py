#!/usr/bin/env python3.14

"""Project Koios policy for one named repository session."""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)
from projectkoios.bootstrap.integrations.herdr.session.launch import (
    CommandRunner,
    HerdrExistingSession,
    HerdrSessionClient,
    HerdrSessionError,
    HerdrTabPlan,
)

_TASK_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_REPOSITORY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_ERROR_LIMIT = 500


class RepositorySessionError(RuntimeError):
    """Error raised when a repository session cannot be planned or opened.

    Parameters
    ----------
    message
        Failure description shown to the operator.
    exit_code
        Process exit code returned by the command-line entry point.
    """

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True, slots=True)
class RepositorySessionRequest:
    """A request to open one named Pi session in a repository.

    Parameters
    ----------
    repository_root
        Absolute path expected to identify the target Git worktree root.
    task
        Lowercase kebab-case task slug used in the deterministic session name.
    focus
        Whether Herdr should focus the newly created tab.

    Notes
    -----
    Constructing this object does not validate the values or open a session.
    Validation occurs when ``plan()`` or ``open()`` is called.
    """

    repository_root: Path
    task: str
    focus: bool = True


@dataclass(frozen=True, slots=True)
class RepositorySessionPlan:
    """A validated plan for opening one repository session.

    Parameters
    ----------
    repository_root
        Canonical target Git worktree root.
    task
        Validated task slug.
    session_name
        Deterministic ``<repository>:<task>`` Pi session name.
    focus
        Planned Herdr focus choice.
    workspace_id
        Validated inherited Herdr workspace identifier.
    herdr_executable
        Resolved Herdr executable path.
    pi_executable
        Resolved Pi executable path.
    tab
        Exact Herdr tab-create command that would be run.

    Notes
    -----
    A plan does not contain tab or pane identifiers because no tab exists yet.
    It does not claim that a later launch will succeed.
    """

    repository_root: Path
    task: str
    session_name: str
    focus: bool
    workspace_id: str
    herdr_executable: Path
    pi_executable: Path
    tab: HerdrTabPlan

    def to_dict(self) -> dict[str, object]:
        """Return the deterministic JSON-ready plan contract.

        Returns
        -------
        dict[str, object]
            Schema-versioned plan data containing canonical identity,
            executables, focus choice, and exact tab-create arguments.

        Notes
        -----
        The returned mapping deliberately omits tab and pane identifiers.
        """
        return {
            "contract": "projectkoios.bootstrap.repository-session-plan",
            "schema_version": 1,
            "kind": "plan",
            "cwd": str(self.repository_root),
            "task": self.task,
            "session_name": self.session_name,
            "focus": self.focus,
            "workspace_id": self.workspace_id,
            "herdr_executable": str(self.herdr_executable),
            "pi_executable": str(self.pi_executable),
            "tab_create_arguments": list(self.tab.arguments),
        }


@dataclass(frozen=True, slots=True)
class RepositorySessionLaunch:
    """The result of starting a named Pi session in Herdr.

    Parameters
    ----------
    repository_root
        Canonical launched worktree root.
    task
        Validated task slug.
    session_name
        Exact Pi session name supplied to the process.
    tab_id
        Tab identifier returned by Herdr.
    pane_id
        Root pane identifier returned by Herdr.
    herdr_executable
        Resolved Herdr executable used for the launch.
    pi_executable
        Resolved Pi executable passed to Herdr.
    """

    repository_root: Path
    task: str
    session_name: str
    tab_id: str
    pane_id: str
    herdr_executable: Path
    pi_executable: Path

    def to_dict(self) -> dict[str, str]:
        """Return the established live-launch JSON contract.

        Returns
        -------
        dict[str, str]
            Canonical launch evidence, including Herdr-returned identifiers.
        """
        return {
            "repository_root": str(self.repository_root),
            "task": self.task,
            "session_name": self.session_name,
            "tab_id": self.tab_id,
            "pane_id": self.pane_id,
            "herdr_executable": str(self.herdr_executable),
            "pi_executable": str(self.pi_executable),
        }


@dataclass(frozen=True, slots=True)
class RepositorySessionLauncher:
    """Plan and open named Pi sessions for Project Koios repositories.

    Parameters
    ----------
    herdr
        Validated client for Herdr tab and pane operations.
    pi_executable
        Resolved Pi executable used for live launches.

    Notes
    -----
    The launcher validates repositories, tasks, and session names. The Herdr
    client builds and runs Herdr commands. This class does not send intercom
    messages.
    """

    herdr: HerdrSessionClient
    pi_executable: Path

    @classmethod
    def from_environment(
        cls,
        *,
        environ: Mapping[str, str] | None = None,
        find_executable: Callable[[str], str | None] = shutil.which,
        runner: CommandRunner | None = None,
        timeout_seconds: float = 15.0,
    ) -> RepositorySessionLauncher:
        """Create a launcher from the current process environment.

        Parameters
        ----------
        environ
            Environment containing the current Herdr pane information. The
            process environment is used when omitted.
        find_executable
            Resolver used to locate the Pi executable.
        runner
            Optional function used to run Herdr commands in tests.
        timeout_seconds
            Timeout applied to each Herdr command.

        Returns
        -------
        RepositorySessionLauncher
            Launcher with resolved Pi and Herdr executables.

        Raises
        ------
        RepositorySessionError
            If Herdr environment evidence is absent or malformed, Pi cannot be
            resolved, or the observed Herdr version is not the reviewed
            baseline.

        Notes
        -----
        This method runs only ``herdr --version``. It does not list tabs,
        create a tab, start Pi, or send a message.
        """
        environment = dict(os.environ if environ is None else environ)
        try:
            herdr = HerdrSessionClient.from_environment(
                environ=environment,
                runner=runner,
                timeout_seconds=timeout_seconds,
            )
        except HerdrSessionError as error:
            raise _repository_error(error) from error
        pi = find_executable("pi")
        if pi is None:
            raise RepositorySessionError(
                "pi is not available on PATH",
                exit_code=127,
            )
        try:
            herdr.require_reviewed_version()
        except HerdrSessionError as error:
            raise _repository_error(error) from error
        return cls(herdr=herdr, pi_executable=Path(pi).resolve())

    def plan(self, request: RepositorySessionRequest) -> RepositorySessionPlan:
        """Validate the request and return the exact launch plan.

        Parameters
        ----------
        request
            Explicit repository root, task slug, and focus choice.

        Returns
        -------
        RepositorySessionPlan
            Plan containing canonical paths, names, executables, and the exact
            tab-create arguments.

        Raises
        ------
        RepositorySessionError
            If the repository or task is invalid, Herdr returns invalid tab or
            pane data, or a session with the same name already exists.

        Notes
        -----
        Planning lists Herdr tabs and, when a matching tab exists, its panes.
        It never creates a tab or starts a command in a pane.
        """
        worktree = _validate_repository(request.repository_root)
        root = worktree.root
        task = _validate_task(request.task)
        repository_name = worktree.root.name
        if _REPOSITORY_PATTERN.fullmatch(repository_name) is None:
            raise RepositorySessionError(
                "repository directory name cannot form a safe session name"
            )
        session_name = f"{repository_name}:{task}"
        try:
            existing = self.herdr.find_existing_sessions(label=session_name)
            if existing:
                evidence = "; ".join(
                    _format_existing_session(item) for item in existing
                )
                raise RepositorySessionError(
                    _bounded(
                        f"repository session already exists: {session_name}; "
                        f"{evidence}"
                    )
                )
            tab = self.herdr.plan_tab(
                cwd=root,
                label=session_name,
                focus=request.focus,
            )
        except HerdrSessionError as error:
            raise _repository_error(error) from error
        return RepositorySessionPlan(
            repository_root=root,
            task=task,
            session_name=session_name,
            focus=request.focus,
            workspace_id=self.herdr.workspace_id,
            herdr_executable=self.herdr.executable,
            pi_executable=self.pi_executable,
            tab=tab,
        )

    def open(
        self, request: RepositorySessionRequest
    ) -> RepositorySessionLaunch:
        """Create a Herdr tab and start Pi using the validated plan.

        Parameters
        ----------
        request
            Explicit repository-session request.

        Returns
        -------
        RepositorySessionLaunch
            Created tab and pane identifiers together with the session name
            and executable paths.

        Raises
        ------
        RepositorySessionError
            If planning fails, Herdr cannot create the tab, Herdr returns
            invalid identifiers, or Pi cannot be started in the new pane.

        Notes
        -----
        This method always calls ``plan()`` first. If Pi cannot be started
        after the tab is created, the tab remains open and the error names it.
        """
        plan = self.plan(request)
        try:
            tab = self.herdr.create_tab(plan.tab)
        except HerdrSessionError as error:
            raise _repository_error(error) from error
        try:
            self.herdr.run_in_pane(
                pane_id=tab.pane_id,
                argv=(
                    str(self.pi_executable),
                    "--name",
                    plan.session_name,
                ),
            )
        except HerdrSessionError as error:
            raise RepositorySessionError(
                f"{error}; newly created tab {tab.tab_id} with pane "
                f"{tab.pane_id} was left intact",
                exit_code=error.exit_code,
            ) from error
        return RepositorySessionLaunch(
            repository_root=plan.repository_root,
            task=plan.task,
            session_name=plan.session_name,
            tab_id=tab.tab_id,
            pane_id=tab.pane_id,
            herdr_executable=self.herdr.executable,
            pi_executable=self.pi_executable,
        )


def _validate_repository(repository_root: Path) -> GitRepositoryWorktree:
    """Apply local repository and coordination-marker validation."""
    try:
        worktree = GitRepositoryWorktree.from_worktree_root(repository_root)
    except GitRepositoryWorktreeError as error:
        raise RepositorySessionError(_bounded(str(error))) from error
    if not (worktree.root / "AGENTS.md").is_file():
        raise RepositorySessionError("repository root is missing AGENTS.md")
    return worktree


def _validate_task(task: str) -> str:
    """Return a validated lowercase kebab-case task slug."""
    normalized = task.strip()
    if normalized != task or _TASK_PATTERN.fullmatch(normalized) is None:
        raise RepositorySessionError(
            "task must be a lowercase kebab-case slug of at most 64 characters"
        )
    return normalized


def _format_existing_session(session: HerdrExistingSession) -> str:
    """Format bounded existing-session evidence for an operator error."""
    panes = ",".join(session.pane_ids)
    value = f"tab {session.tab_id}, panes {panes}"
    if session.cwds:
        value += ", cwd " + ",".join(session.cwds)
    return value


def _repository_error(error: HerdrSessionError) -> RepositorySessionError:
    """Translate an integration failure without changing its exit code."""
    return RepositorySessionError(str(error), exit_code=error.exit_code)


def _bounded(value: str) -> str:
    """Bound externally derived error text."""
    return value[:_ERROR_LIMIT]


class RepositorySessionCommand:
    """Parse and execute one repository-session plan or launch."""

    def run(self, argv: Sequence[str] | None = None) -> int:
        """Execute the repository-session command.

        Parameters
        ----------
        argv
            Command arguments excluding the executable name. ``None`` uses the
            current process arguments.

        Returns
        -------
        int
            Zero after deterministic JSON, otherwise the bounded error status.
        """
        import argparse

        parser = argparse.ArgumentParser(
            prog="open-repository-session",
            description=(
                "Open one named Project Koios repository session in Herdr."
            ),
        )
        parser.add_argument("--repository-root", required=True, type=Path)
        parser.add_argument("--task", required=True)
        parser.add_argument("--no-focus", action="store_true")
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="emit a validated plan without creating a tab or starting Pi",
        )
        arguments = parser.parse_args(argv)

        request = RepositorySessionRequest(
            repository_root=arguments.repository_root,
            task=arguments.task,
            focus=not arguments.no_focus,
        )
        try:
            launcher = RepositorySessionLauncher.from_environment()
            outcome = (
                launcher.plan(request)
                if arguments.dry_run
                else launcher.open(request)
            )
        except RepositorySessionError as error:
            print(f"error: {error}", file=sys.stderr)
            return error.exit_code

        print(json.dumps(outcome.to_dict(), sort_keys=True))
        return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Execute the repository-session command."""
    return RepositorySessionCommand().run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
