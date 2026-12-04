from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from projectkoios.bootstrap.coordination.repository.session import (
    RepositorySessionError,
    RepositorySessionLauncher,
    RepositorySessionRequest,
)
from projectkoios.bootstrap.integrations.herdr.session.launch import (
    CommandRunner,
    HerdrSessionClient,
)

_REPOSITORY = Path(__file__).parents[6]


def _herdr_environment() -> dict[str, str]:
    return {
        "HERDR_ENV": "1",
        "HERDR_BIN_PATH": "/test/bin/herdr",
        "HERDR_PANE_ID": "w1:p1",
        "HERDR_SOCKET_PATH": "/test/herdr.sock",
        "HERDR_TAB_ID": "w1:t1",
        "HERDR_WORKSPACE_ID": "w1",
    }


def _repository(tmp_path: Path, name: str = "projectkoios-example") -> Path:
    root = tmp_path / name
    root.mkdir()
    (root / ".git").write_text("gitdir: /test/gitdir\n", encoding="utf-8")
    (root / "AGENTS.md").write_text("# Test\n", encoding="utf-8")
    return root


def _launcher(
    runner: CommandRunner,
    *,
    environment: dict[str, str] | None = None,
) -> RepositorySessionLauncher:
    return RepositorySessionLauncher(
        herdr=HerdrSessionClient(
            executable=Path("/test/bin/herdr"),
            workspace_id="w1",
            environment=(
                {"HERDR_WORKSPACE_ID": "w1"}
                if environment is None
                else environment
            ),
            runner=runner,
        ),
        pi_executable=Path("/test/bin/pi"),
    )


def _completed(
    command: tuple[str, ...],
    *,
    returncode: int = 0,
    stdout: str = "",
    stderr: str = "",
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(command, returncode, stdout, stderr)


def _tab_created(command: tuple[str, ...]) -> subprocess.CompletedProcess[str]:
    workspace_index = command.index("--workspace") + 1
    workspace_id = command[workspace_index]
    return _completed(
        command,
        stdout=json.dumps(
            {
                "id": "cli:tab:create",
                "result": {
                    "type": "tab_created",
                    "tab": {"tab_id": f"{workspace_id}:tA"},
                    "root_pane": {"pane_id": f"{workspace_id}:pA"},
                },
            }
        ),
    )


def _tabs_listed(
    command: tuple[str, ...],
    tabs: list[dict[str, object]] | None = None,
) -> subprocess.CompletedProcess[str]:
    return _completed(
        command,
        stdout=json.dumps(
            {
                "id": "cli:tab:list",
                "result": {
                    "type": "tab_list",
                    "tabs": [] if tabs is None else tabs,
                },
            }
        ),
    )


def _panes_listed(
    command: tuple[str, ...],
    panes: list[dict[str, object]],
) -> subprocess.CompletedProcess[str]:
    return _completed(
        command,
        stdout=json.dumps(
            {
                "id": "cli:pane:list",
                "result": {"type": "pane_list", "panes": panes},
            }
        ),
    )


def test_open_runs_named_pi_in_new_herdr_tab(tmp_path: Path) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        if command[1:] == ("--version",):
            return _completed(command, stdout="herdr 0.9.5\n")
        calls.append(command)
        if command[1:3] == ("tab", "list"):
            return _tabs_listed(
                command,
                [
                    {
                        "tab_id": "w1:tExisting",
                        "workspace_id": "w1",
                        "label": "projectkoios-example:other-task",
                    }
                ],
            )
        if command[1:3] == ("tab", "create"):
            return _tab_created(command)
        return _completed(command)

    spawner = RepositorySessionLauncher.from_environment(
        environ=_herdr_environment(),
        find_executable=lambda _command: "/test/bin/pi",
        runner=run,
    )

    launch = spawner.open(RepositorySessionRequest(root, "domain-packages"))

    assert launch.session_name == "projectkoios-example:domain-packages"
    assert launch.tab_id == "w1:tA"
    assert launch.pane_id == "w1:pA"
    assert calls == [
        (
            "/test/bin/herdr",
            "tab",
            "list",
            "--workspace",
            "w1",
        ),
        (
            "/test/bin/herdr",
            "tab",
            "create",
            "--workspace",
            "w1",
            "--cwd",
            str(root.resolve()),
            "--label",
            "projectkoios-example:domain-packages",
            "--focus",
        ),
        (
            "/test/bin/herdr",
            "pane",
            "run",
            "w1:pA",
            "/test/bin/pi",
            "--name",
            "projectkoios-example:domain-packages",
        ),
    ]


def test_no_focus_is_explicit(tmp_path: Path) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        if command[1:] == ("--version",):
            return _completed(command, stdout="herdr 0.9.5\n")
        calls.append(command)
        if command[1:3] == ("tab", "list"):
            return _tabs_listed(command)
        if command[1:3] == ("tab", "create"):
            return _tab_created(command)
        return _completed(command)

    spawner = RepositorySessionLauncher.from_environment(
        environ=_herdr_environment(),
        find_executable=lambda _command: "/test/bin/pi",
        runner=run,
    )

    spawner.open(RepositorySessionRequest(root, "task", focus=False))

    assert calls[1][-1] == "--no-focus"


def test_environment_preflight_fails_closed() -> None:
    with pytest.raises(RepositorySessionError, match="Herdr-managed"):
        RepositorySessionLauncher.from_environment(environ={})

    with pytest.raises(RepositorySessionError, match="HERDR_BIN_PATH"):
        RepositorySessionLauncher.from_environment(environ={"HERDR_ENV": "1"})

    relative = _herdr_environment()
    relative["HERDR_BIN_PATH"] = "herdr"
    with pytest.raises(RepositorySessionError, match="must be absolute"):
        RepositorySessionLauncher.from_environment(environ=relative)


def test_missing_pi_reports_command_not_found() -> None:
    with pytest.raises(RepositorySessionError, match="not available") as raised:
        RepositorySessionLauncher.from_environment(
            environ=_herdr_environment(),
            find_executable=lambda _command: None,
        )

    assert raised.value.exit_code == 127


def test_version_mismatch_stops_before_tab_creation() -> None:
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return _completed(command, stdout="herdr 0.9.4\n")

    with pytest.raises(
        RepositorySessionError,
        match=r"expected 0\.9\.5, observed 0\.9\.4",
    ):
        RepositorySessionLauncher.from_environment(
            environ=_herdr_environment(),
            find_executable=lambda _command: "/test/bin/pi",
            runner=run,
        )

    assert calls == [("/test/bin/herdr", "--version")]


def test_exact_named_session_stops_before_tab_creation(tmp_path: Path) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        if command[1:3] == ("tab", "list"):
            return _tabs_listed(
                command,
                [
                    {
                        "tab_id": "w1:tExisting",
                        "workspace_id": "w1",
                        "label": "projectkoios-example:task",
                    }
                ],
            )
        if command[1:3] == ("pane", "list"):
            return _panes_listed(
                command,
                [
                    {
                        "pane_id": "w1:pExisting",
                        "tab_id": "w1:tExisting",
                        "workspace_id": "w1",
                        "cwd": str(root.resolve()),
                    }
                ],
            )
        raise AssertionError(f"unexpected mutation: {command}")

    spawner = _launcher(run)

    with pytest.raises(
        RepositorySessionError,
        match="repository session already exists",
    ) as raised:
        spawner.open(RepositorySessionRequest(root, "task"))

    message = str(raised.value)
    assert "w1:tExisting" in message
    assert "w1:pExisting" in message
    assert str(root.resolve()) in message
    assert [command[1:3] for command in calls] == [
        ("tab", "list"),
        ("pane", "list"),
    ]


def test_matching_tab_without_valid_pane_evidence_fails_closed(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        if command[1:3] == ("tab", "list"):
            return _tabs_listed(
                command,
                [
                    {
                        "tab_id": "w1:tExisting",
                        "workspace_id": "w1",
                        "label": "projectkoios-example:task",
                    }
                ],
            )
        return _panes_listed(command, [])

    spawner = _launcher(run)

    with pytest.raises(RepositorySessionError, match="omitted"):
        spawner.open(RepositorySessionRequest(root, "task"))

    assert len(calls) == 2


@pytest.mark.parametrize("task", ["", "Upper", "two words", " leading", "a_b"])
def test_invalid_task_stops_before_herdr(tmp_path: Path, task: str) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return _completed(command)

    spawner = _launcher(run, environment={})

    with pytest.raises(RepositorySessionError, match="kebab-case"):
        spawner.open(RepositorySessionRequest(root, task))

    assert calls == []


def test_relative_or_unmarked_root_stops_before_herdr(tmp_path: Path) -> None:
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return _completed(command)

    spawner = _launcher(run, environment={})

    with pytest.raises(RepositorySessionError, match="absolute"):
        spawner.open(
            RepositorySessionRequest(Path("relative/repository"), "task")
        )

    unmarked = tmp_path / "unmarked"
    unmarked.mkdir()
    with pytest.raises(RepositorySessionError, match="Git worktree"):
        spawner.open(RepositorySessionRequest(unmarked, "task"))

    assert calls == []


def test_invalid_tab_list_evidence_stops_before_creation(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return _completed(command, stdout='{"result":{"tab":{}}}')

    spawner = _launcher(run)

    with pytest.raises(RepositorySessionError, match="invalid evidence"):
        spawner.open(RepositorySessionRequest(root, "task"))

    assert len(calls) == 1


def test_other_workspace_evidence_stops_before_pane_run(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        if command[1:] == ("--version",):
            return _completed(command, stdout="herdr 0.9.5\n")
        calls.append(command)
        if command[1:3] == ("tab", "list"):
            return _tabs_listed(command)
        return _completed(
            command,
            stdout=json.dumps(
                {
                    "result": {
                        "tab": {"tab_id": "w2:tA"},
                        "root_pane": {"pane_id": "w2:pA"},
                    }
                }
            ),
        )

    spawner = RepositorySessionLauncher.from_environment(
        environ=_herdr_environment(),
        find_executable=lambda _command: "/test/bin/pi",
        runner=run,
    )

    with pytest.raises(
        RepositorySessionError,
        match="different workspace",
    ):
        spawner.open(RepositorySessionRequest(root, "task"))

    assert len(calls) == 2


def test_executable_launcher_exposes_help() -> None:
    result = subprocess.run(
        [str(_REPOSITORY / "scripts/open-repository-session"), "--help"],
        cwd=_REPOSITORY,
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 0, result.stderr
    assert "--repository-root" in result.stdout
    assert "--task" in result.stdout
    assert "--dry-run" in result.stdout


def test_executable_launcher_delegates_to_importable_module() -> None:
    source = (_REPOSITORY / "scripts/open-repository-session").read_text(
        encoding="utf-8"
    )

    import_statement = (
        "from projectkoios.bootstrap.coordination.repository.session "
        "import main"
    )
    assert import_statement in source
    assert "class RepositorySessionLauncher" not in source
    assert "def _parse_tab_creation" not in source


def test_run_failure_preserves_new_tab_and_bounds_error(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path)
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        if command[1:3] == ("tab", "list"):
            return _tabs_listed(command)
        if command[1:3] == ("tab", "create"):
            return _tab_created(command)
        return _completed(command, returncode=9, stderr="x" * 1000)

    spawner = _launcher(run)

    with pytest.raises(RepositorySessionError, match="left intact") as raised:
        spawner.open(RepositorySessionRequest(root, "task"))

    assert "w1:tA" in str(raised.value)
    assert "w1:pA" in str(raised.value)
    assert len(str(raised.value)) < 600
    assert all("close" not in command for command in calls)
