from __future__ import annotations

import io
import json
import os
import subprocess
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import pytest
from projectkoios.bootstrap.coordination.repository.session import (
    RepositorySessionCommand,
    RepositorySessionError,
    RepositorySessionLauncher,
    RepositorySessionRequest,
)
from projectkoios.bootstrap.integrations.herdr.session.launch import (
    CommandRunner,
    HerdrSessionClient,
)


def _repository(tmp_path: Path, name: str = "projectkoios-example") -> Path:
    root = tmp_path / name
    root.mkdir()
    git_directory = tmp_path / "gitdir"
    git_directory.mkdir()
    (root / ".git").write_text(
        f"gitdir: {git_directory}\n",
        encoding="utf-8",
    )
    (root / "AGENTS.md").write_text("# Test\n", encoding="utf-8")
    return root


def _completed(
    command: tuple[str, ...], *, stdout: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(command, 0, stdout, "")


def _empty_tabs(command: tuple[str, ...]) -> subprocess.CompletedProcess[str]:
    return _completed(
        command,
        stdout=json.dumps({"result": {"type": "tab_list", "tabs": []}}),
    )


def _launcher(runner: CommandRunner) -> RepositorySessionLauncher:
    return RepositorySessionLauncher(
        herdr=HerdrSessionClient(
            executable=Path("/test/bin/herdr"),
            workspace_id="w1",
            environment={"HERDR_WORKSPACE_ID": "w1"},
            runner=runner,
        ),
        pi_executable=Path("/test/bin/pi"),
    )


def test_plan_emits_exact_non_mutating_contract(tmp_path: Path) -> None:
    root = _repository(tmp_path).resolve()
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return _empty_tabs(command)

    plan = _launcher(run).plan(
        RepositorySessionRequest(root, "domain-packages")
    )

    assert plan.to_dict() == {
        "contract": "projectkoios.bootstrap.repository-session-plan",
        "schema_version": 1,
        "kind": "plan",
        "cwd": str(root),
        "task": "domain-packages",
        "session_name": "projectkoios-example:domain-packages",
        "focus": True,
        "workspace_id": "w1",
        "herdr_executable": "/test/bin/herdr",
        "pi_executable": "/test/bin/pi",
        "tab_create_arguments": [
            "/test/bin/herdr",
            "tab",
            "create",
            "--workspace",
            "w1",
            "--cwd",
            str(root),
            "--label",
            "projectkoios-example:domain-packages",
            "--focus",
        ],
    }
    assert calls == [("/test/bin/herdr", "tab", "list", "--workspace", "w1")]


def test_plan_preserves_no_focus(tmp_path: Path) -> None:
    root = _repository(tmp_path)

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        return _empty_tabs(command)

    plan = _launcher(run).plan(
        RepositorySessionRequest(root, "task", focus=False)
    )

    assert plan.focus is False
    assert plan.tab.arguments[-1] == "--no-focus"


def test_plan_rejects_existing_session_without_mutation(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path).resolve()
    calls: list[tuple[str, ...]] = []

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        if command[1:3] == ("tab", "list"):
            return _completed(
                command,
                stdout=json.dumps(
                    {
                        "result": {
                            "type": "tab_list",
                            "tabs": [
                                {
                                    "tab_id": "w1:tExisting",
                                    "workspace_id": "w1",
                                    "label": "projectkoios-example:task",
                                }
                            ],
                        }
                    }
                ),
            )
        if command[1:3] == ("pane", "list"):
            return _completed(
                command,
                stdout=json.dumps(
                    {
                        "result": {
                            "type": "pane_list",
                            "panes": [
                                {
                                    "pane_id": "w1:pExisting",
                                    "tab_id": "w1:tExisting",
                                    "workspace_id": "w1",
                                    "cwd": str(root),
                                }
                            ],
                        }
                    }
                ),
            )
        raise AssertionError(f"unexpected mutation: {command}")

    with pytest.raises(
        RepositorySessionError,
        match="repository session already exists",
    ):
        _launcher(run).plan(RepositorySessionRequest(root, "task"))

    assert [command[1:3] for command in calls] == [
        ("tab", "list"),
        ("pane", "list"),
    ]


def test_plan_and_open_share_input_failures(tmp_path: Path) -> None:
    root = _repository(tmp_path)

    def run(
        command: tuple[str, ...],
        _environment: object,
        _timeout: float,
    ) -> subprocess.CompletedProcess[str]:
        raise AssertionError(f"unexpected Herdr call: {command}")

    launcher = _launcher(run)
    request = RepositorySessionRequest(root, "Upper")
    failures: list[tuple[int, str]] = []

    for operation in (launcher.plan, launcher.open):
        with pytest.raises(RepositorySessionError) as raised:
            operation(request)
        failures.append((raised.value.exit_code, str(raised.value)))

    assert failures[0] == failures[1]


def test_cli_output_is_byte_stable_and_creates_nothing(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path).resolve()
    binary_directory = tmp_path / "bin"
    binary_directory.mkdir()
    mutation_marker = tmp_path / "mutation"
    herdr = binary_directory / "herdr"
    herdr.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "--version" ]; then\n'
        "  printf 'herdr 0.9.5\\n'\n"
        'elif [ "$1" = "tab" ] && [ "$2" = "list" ]; then\n'
        "  printf '%s\\n' "
        '\'{"result":{"type":"tab_list","tabs":[]}}\'\n'
        "else\n"
        f"  printf mutation > {mutation_marker}\n"
        "  exit 99\n"
        "fi\n",
        encoding="utf-8",
    )
    pi = binary_directory / "pi"
    pi.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    herdr.chmod(0o755)
    pi.chmod(0o755)
    environment = {
        **os.environ,
        "PATH": str(binary_directory) + os.pathsep + os.environ["PATH"],
        "HERDR_ENV": "1",
        "HERDR_BIN_PATH": str(herdr),
        "HERDR_PANE_ID": "w1:p1",
        "HERDR_SOCKET_PATH": str(tmp_path / "herdr.sock"),
        "HERDR_TAB_ID": "w1:t1",
        "HERDR_WORKSPACE_ID": "w1",
    }
    arguments = (
        "--repository-root",
        str(root),
        "--task",
        "domain-packages",
        "--dry-run",
    )

    results: list[tuple[int, str, str]] = []
    for _ in range(2):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            patch.dict(os.environ, environment, clear=True),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            returncode = RepositorySessionCommand().run(arguments)
        results.append((returncode, stdout.getvalue(), stderr.getvalue()))

    assert all(returncode == 0 for returncode, _stdout, _stderr in results)
    assert results[0][1] == results[1][1]
    assert results[0][2] == results[1][2] == ""
    payload = json.loads(results[0][1])
    assert payload["kind"] == "plan"
    assert payload["cwd"] == str(root)
    assert payload["tab_create_arguments"][-1] == "--focus"
    assert "tab_id" not in payload
    assert "pane_id" not in payload
    assert not mutation_marker.exists()
