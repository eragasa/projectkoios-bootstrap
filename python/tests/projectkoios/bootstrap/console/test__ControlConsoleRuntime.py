from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest
from projectkoios.bootstrap.console import runtime as runtime_module
from projectkoios.bootstrap.console.runtime import (
    ControlConsoleProcess,
    ControlConsoleRuntime,
    ControlConsoleRuntimeError,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_WORKSPACE_ID = "ws_10db79a1fac9422da4c192e5d87954a5"


def _repository(tmp_path: Path) -> Path:
    root = tmp_path / "projectkoios-bootstrap"
    config = (
        root / "typescript/apps/control/console/control-console.config.json"
    )
    config.parent.mkdir(parents=True)
    config.write_text(
        json.dumps(
            {
                "workspace": {
                    "id": _WORKSPACE_ID,
                    "label": "Project Koios Bootstrap",
                },
                "repository_root": "../../../..",
                "server": {"host": "127.0.0.1", "port": 4320},
                "documents": {
                    "configuration_path": (
                        "specs/json/document-families/configuration.json"
                    )
                },
            }
        )
    )
    (root / ".git").mkdir()
    family_schema = root / "specs/json/document-families/schema/v0/schema.json"
    family_schema.parent.mkdir(parents=True)
    family_schema.write_bytes(
        (
            _REPOSITORY_ROOT
            / "specs/json/document-families/schema/v0/schema.json"
        ).read_bytes()
    )
    family_config = root / "specs/json/document-families/configuration.json"
    family_config.write_text(
        json.dumps(
            {
                "$schema": (
                    "https://projectkoios.com/specs/json/"
                    "document-families/schema/v0/schema.json"
                ),
                "schema_version": 1,
                "families": [
                    {
                        "name": "Tasks",
                        "document_type": "tasks",
                        "source_root": "specs/json/tasks",
                        "output_root": "docs/tasks",
                        "schema_path": "specs/json/tasks/schema/v0/schema.json",
                    }
                ],
            }
        )
    )
    task_schema = root / "specs/json/tasks/schema/v0/schema.json"
    task_schema.parent.mkdir(parents=True)
    task_schema.write_bytes(
        (
            _REPOSITORY_ROOT / "specs/json/tasks/schema/v0/schema.json"
        ).read_bytes()
    )
    (root / "specs/json/tasks/example.json").write_text("{}\n")
    output = root / "docs/tasks/example.md"
    output.parent.mkdir(parents=True)
    output.write_text("# fixture\n")
    (root / "AGENTS.md").write_text("# test\n")
    (root / "typescript/node_modules").mkdir(parents=True)
    peer = (
        root / "typescript/apps/control/console/dist/server/server/pi-peer.js"
    )
    peer.parent.mkdir(parents=True)
    peer.write_text("// test peer\n")
    return root


def test__ControlConsoleProcess__json__round_trips(tmp_path: Path) -> None:
    root = tmp_path.resolve()
    process = ControlConsoleProcess(
        pid=42,
        token="token",
        repository_root=root,
        url="http://127.0.0.1:4320",
    )

    assert ControlConsoleProcess.from_json(process.to_json()) == process


def test__ControlConsoleRuntime__from_cwd__finds_owner(tmp_path: Path) -> None:
    root = _repository(tmp_path)
    nested = root / "typescript/apps/control/console"

    runtime = ControlConsoleRuntime.from_cwd(nested)

    assert runtime.repository_root == root.resolve()
    assert runtime.workspace.worktree.root == root.resolve()
    assert runtime.workspace.identity.workspace_id == _WORKSPACE_ID
    assert runtime.workspace_resolver.resolve() is runtime.workspace


def test__ControlConsoleRuntime__rejects_invalid_workspace_before_start(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path)
    config = (
        root / "typescript/apps/control/console/control-console.config.json"
    )
    values = json.loads(config.read_text())
    values["repository_root"] = "../../../specs"
    config.write_text(json.dumps(values))

    with pytest.raises(
        ControlConsoleRuntimeError,
        match="repository workspace configuration is invalid",
    ):
        ControlConsoleRuntime(root)


def test__ControlConsoleRuntime__start__rejects_changed_workspace(
    tmp_path: Path,
) -> None:
    root = _repository(tmp_path)
    runtime = ControlConsoleRuntime(root)
    config = (
        root / "typescript/apps/control/console/control-console.config.json"
    )
    values = json.loads(config.read_text())
    values["workspace"]["label"] = "Changed after preflight"
    config.write_text(json.dumps(values))

    with pytest.raises(
        ControlConsoleRuntimeError,
        match="repository workspace changed after preflight",
    ):
        runtime.start()


def test__ControlConsoleRuntime__start__uses_fastapi_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _repository(tmp_path)
    output = io.StringIO()
    runtime = ControlConsoleRuntime(
        root, environ={"PATH": "/test/bin"}, stdout=output
    )
    runtime.runtime_directory = tmp_path / "runtime"
    runtime.state_path = runtime.runtime_directory / "process.json"
    runtime.log_path = runtime.runtime_directory / "server.log"
    run_calls: list[tuple[list[str], Path]] = []
    popen_calls: list[dict[str, Any]] = []

    def fake_which(command: str, *, path: str | None = None) -> str:
        assert path == "/test/bin"
        return f"/test/bin/{command}"

    def fake_run(
        arguments: list[str],
        *,
        cwd: Path,
        env: dict[str, str],
        stdin: int,
        check: bool,
    ) -> subprocess.CompletedProcess[str]:
        run_calls.append((arguments, cwd))
        return subprocess.CompletedProcess(arguments, 0)

    class FakeProcess:
        pid = 321

    def fake_popen(arguments: list[str], **keywords: Any) -> FakeProcess:
        popen_calls.append({"arguments": arguments, **keywords})
        return FakeProcess()

    monkeypatch.setattr(runtime_module.shutil, "which", fake_which)
    monkeypatch.setattr(runtime_module.subprocess, "run", fake_run)
    monkeypatch.setattr(runtime_module.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(
        runtime_module, "_project_endpoint_ready", lambda _url: False
    )
    monkeypatch.setattr(runtime, "_wait_until_ready", lambda _identity: True)

    process = runtime.start()

    assert run_calls == [
        (["/test/bin/npm", "--prefix", "typescript", "run", "build"], root)
    ]
    assert process.pid == 321
    assert process.url == "http://127.0.0.1:4320"
    assert popen_calls[0]["arguments"][:6] == [
        runtime_module.sys.executable,
        "-m",
        "projectkoios.bootstrap.console.server",
        "--config",
        str(
            root / "typescript/apps/control/console/control-console.config.json"
        ),
        "--validated-workspace",
    ]
    arguments = popen_calls[0]["arguments"]
    assert popen_calls[0]["cwd"] == root
    workspace_index = arguments.index("--validated-workspace")
    validated_workspace = json.loads(arguments[workspace_index + 1])
    assert validated_workspace == {
        "schema": "projectkoios.bootstrap.validated-workspace:1",
        "identity": runtime.workspace.public_mapping(),
        "repositoryRoot": str(runtime.workspace.worktree.root),
        "taskConfigurationPath": str(runtime.workspace.task_configuration_path),
        "taskSourceRoot": str(runtime.workspace.task_source_root),
        "taskOutputRoot": str(runtime.workspace.task_output_root),
        "taskSchemaPath": str(runtime.workspace.task_schema_path),
        "piAgentDirectory": str(runtime.workspace.pi_agent_root),
        "piSessionRoot": str(runtime.workspace.pi_session_root),
        "piSessionDirectory": str(runtime.workspace.pi_session_directory),
        "sharedSpaceRoot": str(runtime.workspace.shared_space_root),
    }
    assert arguments[-2] == "--runtime-token"
    assert popen_calls[0]["start_new_session"] is True
    assert (
        ControlConsoleProcess.from_json(runtime.state_path.read_text())
        == process
    )
    assert (
        "control console started at http://127.0.0.1:4320" in output.getvalue()
    )


def test__ControlConsoleRuntime__start__rejects_unmanaged_listener(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runtime = ControlConsoleRuntime(_repository(tmp_path))
    monkeypatch.setattr(
        runtime_module, "_project_endpoint_ready", lambda _url: True
    )

    with pytest.raises(
        ControlConsoleRuntimeError,
        match="already listening without managed state",
    ):
        runtime.start()


def test__ControlConsoleRuntime__terminate__escalates_verified_process_group(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runtime = ControlConsoleRuntime(_repository(tmp_path))
    identity = ControlConsoleProcess(
        pid=321,
        token="managed-token",
        repository_root=runtime.repository_root,
        url="http://127.0.0.1:4320",
    )
    forced = False
    signals: list[tuple[str, int, int]] = []

    def exists(_pid: int) -> bool:
        return not forced

    def terminate(pid: int, sent: int) -> None:
        signals.append(("process", pid, sent))

    def force(group: int, sent: int) -> None:
        nonlocal forced
        signals.append(("group", group, sent))
        forced = True

    monkeypatch.setattr(runtime, "_process_exists", exists)
    monkeypatch.setattr(runtime, "_process_matches", lambda _identity: True)
    monkeypatch.setattr(runtime_module.os, "kill", terminate)
    monkeypatch.setattr(runtime_module.os, "getpgid", lambda _pid: 321)
    monkeypatch.setattr(runtime_module.os, "killpg", force)
    monkeypatch.setattr(runtime_module, "_GRACEFUL_STOP_SECONDS", 0.0)
    monkeypatch.setattr(runtime_module, "_FORCE_STOP_SECONDS", 0.0)

    runtime._terminate(identity)

    assert signals == [
        ("process", 321, runtime_module.signal.SIGTERM),
        ("group", 321, runtime_module.signal.SIGKILL),
    ]


def test__ControlConsoleRuntime__wait_for_process_exit__accepts_zombie(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A zombie child is reaped and accepted as an exited process."""
    runtime = ControlConsoleRuntime(_repository(tmp_path))
    waited: list[tuple[int, int]] = []

    def waitpid(pid: int, options: int) -> tuple[int, int]:
        waited.append((pid, options))
        return pid, 0

    monkeypatch.setattr(runtime, "_process_exists", lambda _pid: True)
    monkeypatch.setattr(runtime, "_process_is_zombie", lambda _pid: True)
    monkeypatch.setattr(runtime_module.os, "waitpid", waitpid)

    assert runtime._wait_for_process_exit(321, 0.0) is True
    assert waited == [(321, runtime_module.os.WNOHANG)]


def test__ControlConsoleRuntime__stop__accepts_unreaped_zombie(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A non-child zombie does not make a completed shutdown fail."""
    root = _repository(tmp_path)
    runtime = ControlConsoleRuntime(root)
    runtime.runtime_directory.mkdir(parents=True)
    process = ControlConsoleProcess(
        pid=999,
        token="managed-token",
        repository_root=root.resolve(),
        url="http://127.0.0.1:4320",
    )
    runtime.state_path.write_text(process.to_json())
    monkeypatch.setattr(runtime, "_process_exists", lambda _pid: True)
    monkeypatch.setattr(runtime, "_process_matches", lambda _identity: True)
    monkeypatch.setattr(runtime, "_terminate", lambda _identity: None)
    monkeypatch.setattr(runtime, "_process_is_zombie", lambda _pid: True)

    runtime.stop()

    assert not runtime.state_path.exists()


def test__ControlConsoleRuntime__stop__removes_stale_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _repository(tmp_path)
    output = io.StringIO()
    runtime = ControlConsoleRuntime(root, stdout=output)
    runtime.runtime_directory.mkdir(parents=True)
    process = ControlConsoleProcess(
        pid=999,
        token="stale",
        repository_root=root.resolve(),
        url="http://127.0.0.1:4320",
    )
    runtime.state_path.write_text(process.to_json())
    monkeypatch.setattr(runtime, "_process_exists", lambda _pid: False)

    runtime.stop()

    assert not runtime.state_path.exists()
    assert output.getvalue() == "removed stale control-console state\n"


def test__ControlConsoleRuntime__stop__refuses_pid_reuse(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _repository(tmp_path)
    runtime = ControlConsoleRuntime(root)
    runtime.runtime_directory.mkdir(parents=True)
    process = ControlConsoleProcess(
        pid=999,
        token="expected",
        repository_root=root.resolve(),
        url="http://127.0.0.1:4320",
    )
    runtime.state_path.write_text(process.to_json())
    monkeypatch.setattr(runtime, "_process_exists", lambda _pid: True)
    monkeypatch.setattr(runtime, "_process_matches", lambda _identity: False)

    with pytest.raises(ControlConsoleRuntimeError, match="refusing to stop"):
        runtime.stop()
