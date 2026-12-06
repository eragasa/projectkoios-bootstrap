from __future__ import annotations

import json
from pathlib import Path

from projectkoios.bootstrap.bridge.stdio import BridgeError
from projectkoios.bootstrap.cli.adapter import TaskContextCommand
from projectkoios.bootstrap.harness.task.context import (
    TaskContextError,
    TaskContextEvidence,
    TaskContextRequest,
    compose_task_context,
)


def test_flat_module_remains_a_thin_compatibility_import() -> None:
    from projectkoios.bootstrap.harness import task_context as compatibility

    assert compatibility.TaskContextCommand is TaskContextCommand
    assert compatibility.TaskContextError is TaskContextError
    assert compatibility.TaskContextRequest is TaskContextRequest
    assert compatibility.compose_task_context is compose_task_context


def test__TaskContextCommand__run__renders_composed_json(
    tmp_path: Path,
    capfd,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    task_path = "docs/tasks/example/index.md"
    evidence = {
        "repository_root": str(repository),
        "worktrees": [
            {
                "branch": "master",
                "exists": True,
                "head": "a" * 40,
                "path": str(repository),
            }
        ],
        "tasks": [
            {
                "branch": "master",
                "head": "a" * 40,
                "path": task_path,
                "present_at_head": True,
                "sha256": "b" * 64,
                "tracked": True,
                "worktree": str(repository),
            }
        ],
        "sessions": [
            {
                "cwd": str(repository),
                "id": "session-1",
                "name": "repository:example",
                "status": "idle",
            }
        ],
    }

    evidence_record = TaskContextEvidence.from_bridge(evidence)
    status = TaskContextCommand(
        lambda request: compose_task_context(request, evidence_record)
    ).run(
        (
            "--repository-root",
            str(repository),
            "--worktree",
            str(repository),
            "--task-path",
            task_path,
            "--owner",
            "repository",
            "--session",
            "repository:example",
            "--no-artifact-root",
            "--require-verified",
        )
    )

    captured = capfd.readouterr()
    assert status == 0
    assert captured.err == ""
    assert json.loads(captured.out)["verified"] is True


def test__TaskContextCommand__run__reports_bridge_failure(
    tmp_path: Path,
    capfd,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()

    def fail(_request: TaskContextRequest):
        raise BridgeError("bridge failed")

    status = TaskContextCommand(fail).run(
        ("--repository-root", str(repository))
    )

    captured = capfd.readouterr()
    assert status == 2
    assert "bridge failed" in captured.err
