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


def _repository(tmp_path: Path) -> Path:
    root = tmp_path / "projectkoios-bootstrap"
    config = (
        root / "typescript/apps/control/console/control-console.config.json"
    )
    config.parent.mkdir(parents=True)
    config.write_text(
        json.dumps({"server": {"host": "127.0.0.1", "port": 4320}})
    )
    (root / "AGENTS.md").write_text("# test\n")
    (root / "typescript/node_modules").mkdir(parents=True)
    server = root / "typescript/apps/control/console/dist/server/server/main.js"
    server.parent.mkdir(parents=True)
    server.write_text("// test server\n")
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


def test__ControlConsoleRuntime__start__uses_direct_node_process(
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
    assert popen_calls[0]["arguments"][:4] == [
        "/test/bin/node",
        str(
            root / "typescript/apps/control/console/dist/server/server/main.js"
        ),
        "--config",
        str(
            root / "typescript/apps/control/console/control-console.config.json"
        ),
    ]
    assert popen_calls[0]["arguments"][-2] == "--runtime-token"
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
