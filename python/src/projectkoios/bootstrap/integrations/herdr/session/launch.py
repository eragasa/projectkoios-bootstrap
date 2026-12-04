"""Herdr operations used to launch named Pi sessions.

This module owns Herdr environment selection, reviewed-version evidence,
deterministic tab and pane commands, bounded invocation failures, and response
validation. Repository and task policy belongs to
:mod:`projectkoios.bootstrap.coordination.repository.session`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any

from projectkoios.bootstrap.adapters.base import Integration
from projectkoios.bootstrap.integrations.herdr.version import (
    HerdrVersionError,
    require_reviewed_herdr_version,
)

_WORKSPACE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
_PANE_PATTERN = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9_.-]*:p[A-Za-z0-9][A-Za-z0-9_.-]*$"
)
_TAB_PATTERN = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9_.-]*:t[A-Za-z0-9][A-Za-z0-9_.-]*$"
)
_ERROR_LIMIT = 500

CommandRunner = Callable[
    [tuple[str, ...], Mapping[str, str], float],
    subprocess.CompletedProcess[str],
]


class HerdrSessionError(RuntimeError):
    """Error raised when a Herdr session operation fails.

    Parameters
    ----------
    message
        Failure description shown to the operator.
    exit_code
        Process exit code retained by the coordination entry point.
    """

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True, slots=True)
class HerdrExistingSession:
    """An existing Herdr tab whose label matches a session name.

    Parameters
    ----------
    tab_id
        Matching tab identifier.
    pane_ids
        Sorted pane identifiers currently belonging to the tab.
    cwds
        Sorted non-empty cwd values reported for those panes.
    """

    tab_id: str
    pane_ids: tuple[str, ...]
    cwds: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class HerdrTabPlan:
    """The exact command for creating a Herdr tab.

    Parameters
    ----------
    workspace_id
        Validated target workspace identifier.
    cwd
        Canonical absolute cwd for the root pane.
    label
        Exact label requested for the new tab.
    focus
        Whether Herdr should focus the created tab.
    arguments
        Complete argument vector, including the resolved Herdr executable.

    Notes
    -----
    The plan has no tab or pane identifiers because Herdr has not created the
    tab yet.
    """

    workspace_id: str
    cwd: Path
    label: str
    focus: bool
    arguments: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class HerdrTab:
    """A Herdr tab and its root pane after successful creation.

    Parameters
    ----------
    tab_id
        Tab identifier returned by Herdr.
    pane_id
        Root pane identifier returned by Herdr.
    """

    tab_id: str
    pane_id: str


@dataclass(frozen=True, slots=True)
class HerdrSessionClient(Integration):
    """A client for listing, creating, and starting commands in Herdr tabs.

    Parameters
    ----------
    executable
        Absolute resolved Herdr executable path.
    workspace_id
        Validated inherited workspace identifier.
    environment
        Environment passed to every Herdr command.
    runner
        Function used to run Herdr commands.
    timeout_seconds
        Positive timeout applied to each Herdr command.

    Notes
    -----
    This client validates Herdr commands and responses. It does not validate
    Project Koios repository paths, task names, or permission to open a tab.
    """

    executable: Path
    workspace_id: str
    environment: Mapping[str, str]
    runner: CommandRunner
    timeout_seconds: float = 15.0

    @classmethod
    def from_environment(
        cls,
        *,
        environ: Mapping[str, str] | None = None,
        runner: CommandRunner | None = None,
        timeout_seconds: float = 15.0,
    ) -> HerdrSessionClient:
        """Create a client from the current Herdr environment.

        Parameters
        ----------
        environ
            Environment containing the Herdr executable, workspace, tab, pane,
            and socket values. The process environment is used when omitted.
        runner
            Optional function used to run Herdr commands in tests.
        timeout_seconds
            Timeout applied to each Herdr command.

        Returns
        -------
        HerdrSessionClient
            Client configured for the current Herdr workspace.

        Raises
        ------
        HerdrSessionError
            If the process is not running in Herdr, a required value is
            missing, or the executable path is invalid.

        Notes
        -----
        This method does not run Herdr. Call ``require_reviewed_version()``
        before using commands that depend on the reviewed Herdr behavior.
        """
        environment = dict(os.environ if environ is None else environ)
        if environment.get("HERDR_ENV") != "1":
            raise HerdrSessionError(
                "repository sessions must be opened from a Herdr-managed pane"
            )
        required = (
            "HERDR_BIN_PATH",
            "HERDR_PANE_ID",
            "HERDR_SOCKET_PATH",
            "HERDR_TAB_ID",
            "HERDR_WORKSPACE_ID",
        )
        missing = [name for name in required if not environment.get(name)]
        if missing:
            raise HerdrSessionError(
                "Herdr-managed environment is missing " + ", ".join(missing)
            )
        executable = Path(environment["HERDR_BIN_PATH"])
        if not executable.is_absolute():
            raise HerdrSessionError("HERDR_BIN_PATH must be absolute")
        workspace_id = environment["HERDR_WORKSPACE_ID"]
        command_runner = _run_command if runner is None else runner
        return cls(
            executable=executable.resolve(),
            workspace_id=workspace_id,
            environment=MappingProxyType(environment),
            runner=command_runner,
            timeout_seconds=timeout_seconds,
        )

    def require_reviewed_version(self) -> None:
        """Check that Herdr matches the reviewed version.

        Raises
        ------
        HerdrSessionError
            If the version command fails, times out, returns invalid output, or
            reports a version other than the reviewed baseline.

        Notes
        -----
        This method runs only ``herdr --version``.
        """
        try:
            require_reviewed_herdr_version(
                self.environment,
                runner=self.runner,
                timeout_seconds=self.timeout_seconds,
            )
        except HerdrVersionError as error:
            raise HerdrSessionError(
                str(error), exit_code=error.exit_code
            ) from error

    def find_existing_sessions(
        self, *, label: str
    ) -> tuple[HerdrExistingSession, ...]:
        """Find tabs in the current workspace with an exact label.

        Parameters
        ----------
        label
            Exact tab label to match.

        Returns
        -------
        tuple[HerdrExistingSession, ...]
            Matching tabs in sorted identifier order. The tuple is empty when
            no tab matches.

        Raises
        ------
        HerdrSessionError
            If tab or pane listing fails or returns invalid data.

        Notes
        -----
        Pane listing occurs only when at least one tab label matches.
        """
        workspace_id = self._validated_workspace_id()
        tabs_result = self._invoke(
            (
                str(self.executable),
                "tab",
                "list",
                "--workspace",
                workspace_id,
            ),
            operation="tab list",
        )
        tab_ids = _parse_matching_tab_ids(
            tabs_result.stdout,
            expected_workspace_id=workspace_id,
            label=label,
        )
        if not tab_ids:
            return ()
        panes_result = self._invoke(
            (
                str(self.executable),
                "pane",
                "list",
                "--workspace",
                workspace_id,
            ),
            operation="pane list",
        )
        return _parse_existing_sessions(
            panes_result.stdout,
            expected_workspace_id=workspace_id,
            tab_ids=tab_ids,
        )

    def plan_tab(self, *, cwd: Path, label: str, focus: bool) -> HerdrTabPlan:
        """Build the exact command for creating a tab.

        Parameters
        ----------
        cwd
            Absolute cwd for the tab's root pane.
        label
            Exact label for the new tab.
        focus
            Whether Herdr should focus the new tab.

        Returns
        -------
        HerdrTabPlan
            Tab details and the complete command argument vector.

        Raises
        ------
        HerdrSessionError
            If ``cwd`` is not absolute.

        Notes
        -----
        This method does not run Herdr.
        """
        workspace_id = self._validated_workspace_id()
        if not cwd.is_absolute():
            raise HerdrSessionError("tab cwd must be absolute")
        arguments = (
            str(self.executable),
            "tab",
            "create",
            "--workspace",
            workspace_id,
            "--cwd",
            str(cwd),
            "--label",
            label,
            "--focus" if focus else "--no-focus",
        )
        return HerdrTabPlan(
            workspace_id=workspace_id,
            cwd=cwd,
            label=label,
            focus=focus,
            arguments=arguments,
        )

    def create_tab(self, plan: HerdrTabPlan) -> HerdrTab:
        """Create a tab from a plan produced by this client.

        Parameters
        ----------
        plan
            Exact tab plan to execute.

        Returns
        -------
        HerdrTab
            Validated tab and root pane identifiers returned by Herdr.

        Raises
        ------
        HerdrSessionError
            If the plan does not match this client, tab creation fails, or
            Herdr returns invalid identifiers.
        """
        expected = self.plan_tab(
            cwd=plan.cwd,
            label=plan.label,
            focus=plan.focus,
        )
        if plan != expected:
            raise HerdrSessionError(
                "tab plan does not match this Herdr session client"
            )
        created = self._invoke(plan.arguments, operation="tab create")
        tab_id, pane_id = _parse_tab_creation(
            created.stdout,
            expected_workspace_id=plan.workspace_id,
        )
        return HerdrTab(tab_id=tab_id, pane_id=pane_id)

    def run_in_pane(self, *, pane_id: str, argv: tuple[str, ...]) -> None:
        """Start a command in a pane in the current workspace.

        Parameters
        ----------
        pane_id
            Herdr pane identifier in the current workspace.
        argv
            Non-empty command and argument vector.

        Raises
        ------
        HerdrSessionError
            If the pane identifier or command is invalid, or Herdr cannot start
            the command.
        """
        workspace_id = self._validated_workspace_id()
        if (
            _PANE_PATTERN.fullmatch(pane_id) is None
            or pane_id.partition(":")[0] != workspace_id
        ):
            raise HerdrSessionError("pane id has an invalid format")
        if not argv:
            raise HerdrSessionError("pane command must not be empty")
        self._invoke(
            (str(self.executable), "pane", "run", pane_id, *argv),
            operation="pane run",
        )

    def _validated_workspace_id(self) -> str:
        """Return the workspace identifier after validating its format."""
        if _WORKSPACE_PATTERN.fullmatch(self.workspace_id) is None:
            raise HerdrSessionError("HERDR_WORKSPACE_ID has an invalid format")
        return self.workspace_id

    def _invoke(
        self, command: tuple[str, ...], *, operation: str
    ) -> subprocess.CompletedProcess[str]:
        try:
            result = self.runner(
                command, self.environment, self.timeout_seconds
            )
        except subprocess.TimeoutExpired as error:
            raise HerdrSessionError(f"Herdr {operation} timed out") from error
        except OSError as error:
            raise HerdrSessionError(
                f"could not execute Herdr: {_bounded(str(error))}",
                exit_code=127,
            ) from error
        if result.returncode != 0:
            detail = _bounded(result.stderr.strip())
            suffix = f": {detail}" if detail else ""
            raise HerdrSessionError(f"Herdr {operation} failed{suffix}")
        return result


def _parse_matching_tab_ids(
    output: str,
    *,
    expected_workspace_id: str,
    label: str,
) -> tuple[str, ...]:
    result = _parse_cli_result(output, operation="tab list")
    if result.get("type") != "tab_list":
        raise HerdrSessionError("Herdr tab list returned invalid evidence")
    tabs = result.get("tabs")
    if not isinstance(tabs, list):
        raise HerdrSessionError("Herdr tab list returned invalid evidence")

    seen: set[str] = set()
    matching: list[str] = []
    for tab in tabs:
        if not isinstance(tab, dict):
            raise HerdrSessionError("Herdr tab list returned invalid evidence")
        tab_id = tab.get("tab_id")
        workspace_id = tab.get("workspace_id")
        observed_label = tab.get("label")
        if (
            not isinstance(tab_id, str)
            or _TAB_PATTERN.fullmatch(tab_id) is None
            or tab_id in seen
            or workspace_id != expected_workspace_id
            or tab_id.partition(":")[0] != expected_workspace_id
            or not isinstance(observed_label, str)
        ):
            raise HerdrSessionError("Herdr tab list returned invalid evidence")
        seen.add(tab_id)
        if observed_label == label:
            matching.append(tab_id)
    return tuple(sorted(matching))


def _parse_existing_sessions(
    output: str,
    *,
    expected_workspace_id: str,
    tab_ids: tuple[str, ...],
) -> tuple[HerdrExistingSession, ...]:
    result = _parse_cli_result(output, operation="pane list")
    if result.get("type") != "pane_list":
        raise HerdrSessionError("Herdr pane list returned invalid evidence")
    panes = result.get("panes")
    if not isinstance(panes, list):
        raise HerdrSessionError("Herdr pane list returned invalid evidence")

    requested = set(tab_ids)
    pane_ids_by_tab: dict[str, list[str]] = {tab_id: [] for tab_id in tab_ids}
    cwds_by_tab: dict[str, set[str]] = {tab_id: set() for tab_id in tab_ids}
    seen_panes: set[str] = set()
    for pane in panes:
        if not isinstance(pane, dict):
            raise HerdrSessionError("Herdr pane list returned invalid evidence")
        pane_id = pane.get("pane_id")
        tab_id = pane.get("tab_id")
        workspace_id = pane.get("workspace_id")
        cwd = pane.get("cwd")
        if (
            not isinstance(pane_id, str)
            or _PANE_PATTERN.fullmatch(pane_id) is None
            or pane_id in seen_panes
            or not isinstance(tab_id, str)
            or _TAB_PATTERN.fullmatch(tab_id) is None
            or workspace_id != expected_workspace_id
            or pane_id.partition(":")[0] != expected_workspace_id
            or tab_id.partition(":")[0] != expected_workspace_id
            or (cwd is not None and not isinstance(cwd, str))
        ):
            raise HerdrSessionError("Herdr pane list returned invalid evidence")
        seen_panes.add(pane_id)
        if tab_id in requested:
            pane_ids_by_tab[tab_id].append(pane_id)
            if cwd:
                cwds_by_tab[tab_id].add(cwd)

    if any(not pane_ids_by_tab[tab_id] for tab_id in tab_ids):
        raise HerdrSessionError(
            "Herdr pane list omitted a matching tab's panes"
        )
    return tuple(
        HerdrExistingSession(
            tab_id=tab_id,
            pane_ids=tuple(sorted(pane_ids_by_tab[tab_id])),
            cwds=tuple(sorted(cwds_by_tab[tab_id])),
        )
        for tab_id in tab_ids
    )


def _parse_tab_creation(
    output: str, *, expected_workspace_id: str
) -> tuple[str, str]:
    result = _parse_cli_result(output, operation="tab create")
    tab = result.get("tab")
    pane = result.get("root_pane")
    if not isinstance(tab, dict) or not isinstance(pane, dict):
        raise HerdrSessionError("Herdr tab create returned invalid evidence")
    tab_id = tab.get("tab_id")
    pane_id = pane.get("pane_id")
    if not isinstance(tab_id, str) or _TAB_PATTERN.fullmatch(tab_id) is None:
        raise HerdrSessionError(
            "Herdr tab create did not return a valid tab id"
        )
    if not isinstance(pane_id, str) or _PANE_PATTERN.fullmatch(pane_id) is None:
        raise HerdrSessionError(
            "Herdr tab create did not return a valid pane id"
        )
    if (
        tab_id.partition(":")[0] != expected_workspace_id
        or pane_id.partition(":")[0] != expected_workspace_id
    ):
        raise HerdrSessionError(
            "Herdr tab create returned evidence from a different workspace"
        )
    return tab_id, pane_id


def _parse_cli_result(output: str, *, operation: str) -> dict[str, Any]:
    try:
        payload: Any = json.loads(output)
    except json.JSONDecodeError as error:
        raise HerdrSessionError(
            f"Herdr {operation} returned invalid JSON"
        ) from error
    if not isinstance(payload, dict):
        raise HerdrSessionError(f"Herdr {operation} returned invalid evidence")
    result = payload.get("result", payload)
    if not isinstance(result, dict):
        raise HerdrSessionError(f"Herdr {operation} returned invalid evidence")
    return result


def _run_command(
    command: tuple[str, ...],
    environment: Mapping[str, str],
    timeout_seconds: float,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        check=False,
        capture_output=True,
        env=dict(environment),
        text=True,
        timeout=timeout_seconds,
    )


def _bounded(value: str) -> str:
    return value[:_ERROR_LIMIT]
