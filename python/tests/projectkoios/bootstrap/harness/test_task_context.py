from __future__ import annotations

import json
import subprocess
from collections.abc import Mapping
from pathlib import Path, PurePosixPath

import pytest
from projectkoios.bootstrap.harness import task_context
from projectkoios.bootstrap.harness.task_context import (
    TaskContextCommand,
    TaskContextError,
    TaskContextRequest,
    build_task_context,
)


def _run(*arguments: str, cwd: Path) -> str:
    result = subprocess.run(
        arguments,
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def _repository(tmp_path: Path) -> tuple[Path, Path]:
    repository = tmp_path / "owner-repository"
    repository.mkdir()
    _run("git", "init", "-b", "main", cwd=repository)
    _run("git", "config", "user.name", "Task Context Test", cwd=repository)
    _run(
        "git",
        "config",
        "user.email",
        "task-context@example.invalid",
        cwd=repository,
    )
    task = repository / "docs" / "tasks" / "layout" / "index.md"
    task.parent.mkdir(parents=True)
    task.write_text("# Layout task\n", encoding="utf-8")
    _run("git", "add", ".", cwd=repository)
    _run("git", "commit", "-m", "add task", cwd=repository)

    worktree = tmp_path / "owner-repository-layout"
    _run(
        "git",
        "worktree",
        "add",
        "-b",
        "feature/layout",
        str(worktree),
        cwd=repository,
    )
    feature_task = worktree / "docs" / "tasks" / "layout" / "index.md"
    feature_task.write_text(
        "# Layout task\n\nFeature plan.\n", encoding="utf-8"
    )
    _run("git", "add", ".", cwd=worktree)
    _run("git", "commit", "-m", "evolve task", cwd=worktree)
    return repository, worktree


def _intercom_runner(
    sessions: list[dict[str, str]],
):
    def run(
        command: tuple[str, ...],
        environment: Mapping[str, str],
        timeout_seconds: float,
    ) -> subprocess.CompletedProcess[bytes]:
        assert command[-2:] == ("list", "--json")
        assert timeout_seconds == 10.0
        assert environment == {}
        return subprocess.CompletedProcess(
            command,
            0,
            json.dumps({"ok": True, "sessions": sessions}).encode(),
            b"",
        )

    return run


def _resolver(environment: Mapping[str, str]) -> tuple[str, ...]:
    assert environment == {}
    return ("pi-intercom-test",)


def test_builds_verified_cross_worktree_pointer(tmp_path: Path) -> None:
    repository, worktree = _repository(tmp_path)
    artifact_root = tmp_path / "private-artifacts"
    artifact_root.mkdir()
    sessions = [
        {
            "name": "owner-repository:layout-review",
            "id": "session-1",
            "cwd": str(repository),
            "status": "idle",
        }
    ]

    result = build_task_context(
        TaskContextRequest(
            repository_root=repository,
            worktree=worktree,
            task_path=PurePosixPath("docs/tasks/layout/index.md"),
            owner="owner-repository",
            session_name="owner-repository:layout-review",
            artifact_root=artifact_root,
            require_verified=True,
        ),
        environ={},
        runner=_intercom_runner(sessions),
        intercom_resolver=_resolver,
    )

    assert result["verified"] is True
    assert result["task_context_id"].startswith("task-context:sha256:")
    assert result["registry_id"].startswith("task-registry:sha256:")
    assert result["selected"]["worktree"]["path"] == str(worktree)
    assert result["selected"]["worktree"]["branch"] == "feature/layout"
    assert result["selected"]["task"]["path"] == "docs/tasks/layout/index.md"
    assert result["selected"]["task"]["tracked"] is True
    assert result["selected"]["task"]["present_at_head"] is True
    assert result["selected"]["session"]["cwd"] == str(repository)
    assert result["selected"]["artifact_root"] == str(artifact_root)
    assert len(result["registry"]["worktrees"]) == 2
    assert len(result["registry"]["tasks"]) == 2


def test_require_verified_rejects_missing_selection(tmp_path: Path) -> None:
    repository, _ = _repository(tmp_path)

    with pytest.raises(
        TaskContextError, match="task context is unverified"
    ) as error:
        build_task_context(
            TaskContextRequest(
                repository_root=repository,
                require_verified=True,
            ),
            environ={},
            runner=_intercom_runner([]),
            intercom_resolver=_resolver,
        )

    assert error.value.exit_code == 3


def test_rejects_artifact_root_inside_registered_worktree(
    tmp_path: Path,
) -> None:
    repository, worktree = _repository(tmp_path)
    artifact_root = worktree / ".private"
    artifact_root.mkdir()
    sessions = [
        {
            "name": "owner-repository:layout-review",
            "id": "session-1",
            "cwd": str(repository),
            "status": "idle",
        }
    ]

    with pytest.raises(
        TaskContextError, match="artifact_root_outside_worktrees"
    ):
        build_task_context(
            TaskContextRequest(
                repository_root=repository,
                worktree=worktree,
                task_path=PurePosixPath("docs/tasks/layout/index.md"),
                owner="owner-repository",
                session_name="owner-repository:layout-review",
                artifact_root=artifact_root,
                require_verified=True,
            ),
            environ={},
            runner=_intercom_runner(sessions),
            intercom_resolver=_resolver,
        )


def test_rejects_ambiguous_live_session_name(tmp_path: Path) -> None:
    repository, worktree = _repository(tmp_path)
    artifact_root = tmp_path / "private-artifacts"
    artifact_root.mkdir()
    sessions = [
        {
            "name": "owner-repository:layout-review",
            "id": "session-1",
            "cwd": str(repository),
            "status": "idle",
        },
        {
            "name": "owner-repository:layout-review",
            "id": "session-2",
            "cwd": str(worktree),
            "status": "idle",
        },
    ]

    with pytest.raises(TaskContextError, match="session_unique"):
        build_task_context(
            TaskContextRequest(
                repository_root=repository,
                worktree=worktree,
                task_path=PurePosixPath("docs/tasks/layout/index.md"),
                owner="owner-repository",
                session_name="owner-repository:layout-review",
                artifact_root=artifact_root,
                require_verified=True,
            ),
            environ={},
            runner=_intercom_runner(sessions),
            intercom_resolver=_resolver,
        )


def test_require_verified_rejects_untracked_task(tmp_path: Path) -> None:
    repository, worktree = _repository(tmp_path)
    task = worktree / "docs" / "tasks" / "untracked.md"
    task.write_text("# Untracked task\n", encoding="utf-8")
    artifact_root = tmp_path / "private-artifacts"
    artifact_root.mkdir()
    sessions = [
        {
            "name": "owner-repository:layout-review",
            "id": "session-1",
            "cwd": str(repository),
            "status": "idle",
        }
    ]

    with pytest.raises(TaskContextError, match="task_is_tracked"):
        build_task_context(
            TaskContextRequest(
                repository_root=repository,
                worktree=worktree,
                task_path=PurePosixPath("docs/tasks/untracked.md"),
                owner="owner-repository",
                session_name="owner-repository:layout-review",
                artifact_root=artifact_root,
                require_verified=True,
            ),
            environ={},
            runner=_intercom_runner(sessions),
            intercom_resolver=_resolver,
        )


def test_explicit_no_artifact_root_can_be_verified(tmp_path: Path) -> None:
    repository, worktree = _repository(tmp_path)
    sessions = [
        {
            "name": "owner-repository:layout-review",
            "id": "session-1",
            "cwd": str(worktree),
            "status": "idle",
        }
    ]

    result = build_task_context(
        TaskContextRequest(
            repository_root=repository,
            worktree=worktree,
            task_path=PurePosixPath("docs/tasks/layout/index.md"),
            owner="owner-repository",
            session_name="owner-repository:layout-review",
            artifact_root_not_applicable=True,
            require_verified=True,
        ),
        environ={},
        runner=_intercom_runner(sessions),
        intercom_resolver=_resolver,
    )

    assert result["verified"] is True
    assert result["selected"]["artifact_root"] is None
    assert result["selected"]["artifact_root_not_applicable"] is True


def test__TaskContextCommand__run__renders_canonical_json(
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        task_context,
        "build_task_context",
        lambda _request: {"schema_version": 1, "verified": False},
    )

    status = TaskContextCommand().run(
        ("--repository-root", "/repository"),
    )

    captured = capfd.readouterr()
    assert status == 0
    assert captured.err == ""
    assert json.loads(captured.out) == {
        "schema_version": 1,
        "verified": False,
    }


def test_rejects_invalid_intercom_payload(tmp_path: Path) -> None:
    repository, _ = _repository(tmp_path)

    def invalid_runner(
        command: tuple[str, ...],
        environment: Mapping[str, str],
        timeout_seconds: float,
    ) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess(command, 0, b"not-json", b"")

    with pytest.raises(TaskContextError, match="invalid JSON"):
        build_task_context(
            TaskContextRequest(repository_root=repository),
            environ={},
            runner=invalid_runner,
            intercom_resolver=_resolver,
        )
