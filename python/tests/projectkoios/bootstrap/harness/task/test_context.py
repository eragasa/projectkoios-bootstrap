"""Tests for pure task-context composition."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from projectkoios.bootstrap.harness.task.context import (
    TaskContextDocument,
    TaskContextError,
    TaskContextEvidence,
    TaskContextRequest,
    canonical_task_context_bytes,
    compose_task_context,
)
from projectkoios.serialization.records import BaseTypedRecord

_ROOT = "/tmp/projectkoios-bootstrap"
_TASK = "docs/tasks/coordination/task-context-preflight/index.md"


def _evidence() -> TaskContextEvidence:
    return TaskContextEvidence.from_bridge(
        {
            "repository_root": _ROOT,
            "worktrees": [
                {
                    "branch": "master",
                    "exists": True,
                    "head": "a" * 40,
                    "path": _ROOT,
                }
            ],
            "tasks": [
                {
                    "branch": "master",
                    "head": "a" * 40,
                    "path": _TASK,
                    "present_at_head": True,
                    "sha256": "b" * 64,
                    "tracked": True,
                    "worktree": _ROOT,
                }
            ],
            "sessions": [
                {
                    "cwd": _ROOT,
                    "id": "session-1",
                    "name": "projectkoios-bootstrap:task-context-preflight",
                    "status": "idle",
                }
            ],
        }
    )


def _request(**changes: object) -> TaskContextRequest:
    values: dict[str, object] = {
        "repository_root": _ROOT,
        "worktree": _ROOT,
        "task_path": _TASK,
        "owner": "projectkoios-bootstrap",
        "session_name": "projectkoios-bootstrap:task-context-preflight",
        "artifact_root": None,
        "artifact_root_not_applicable": True,
        "require_verified": True,
    }
    values.update(changes)
    return TaskContextRequest(**values)  # type: ignore[arg-type]


def test__records__use_shared_serialization_foundation() -> None:
    assert issubclass(TaskContextRequest, BaseTypedRecord)
    assert issubclass(TaskContextEvidence, BaseTypedRecord)
    assert issubclass(TaskContextDocument, BaseTypedRecord)


def test__shared_bridge_fixture__composes_in_python() -> None:
    fixture_path = (
        Path(__file__).resolve().parents[6]
        / "specs/json/bridge/task-context-v1.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    request = TaskContextRequest.from_dict(fixture["request"])
    evidence = TaskContextEvidence.from_bridge(fixture["evidence"])
    result = json.loads(compose_task_context(request, evidence).to_json())

    assert result["repository"] == fixture["expected"]["repository"]
    assert result["verified"] is fixture["expected"]["verified"]


def test__compose_task_context__verified_pointer() -> None:
    result = compose_task_context(_request(), _evidence())
    payload = json.loads(canonical_task_context_bytes(result))

    assert payload["verified"] is True
    assert payload["registry"]["repository_root"] == _ROOT
    assert payload["selected"]["task"]["path"] == _TASK
    assert payload["task_context_id"].startswith("task-context:sha256:")
    assert payload["registry_id"].startswith("task-registry:sha256:")


def test__compose_task_context__is_deterministic_and_round_trips() -> None:
    first = compose_task_context(_request(), _evidence())
    second = compose_task_context(_request(), _evidence())

    assert first.to_json() == second.to_json()
    assert (
        TaskContextDocument.from_json(first.to_json()).to_json()
        == first.to_json()
    )


def test__compose_task_context__require_verified_fails_closed() -> None:
    with pytest.raises(TaskContextError, match="session_unique") as captured:
        compose_task_context(_request(session_name="repo:missing"), _evidence())
    assert captured.value.exit_code == 3


def test__compose_task_context__artifact_inside_worktree_is_rejected() -> None:
    with pytest.raises(
        TaskContextError, match="artifact_root_outside_worktrees"
    ):
        compose_task_context(
            _request(
                artifact_root=f"{_ROOT}/artifacts",
                artifact_root_not_applicable=False,
            ),
            _evidence(),
        )


def test__TaskContextEvidence__rejects_malformed_records() -> None:
    malformed: dict[str, Any] = json.loads(_evidence().to_json())
    malformed["tasks"][0]["sha256"] = "not-a-digest"

    with pytest.raises(TaskContextError, match="invalid sha256"):
        TaskContextEvidence.from_bridge(malformed)


def test__TaskContextRequest__rejects_unsafe_task_path() -> None:
    with pytest.raises(TaskContextError, match="safe repository-relative"):
        _request(task_path="docs/tasks/../secret.md")


def test__context_module__contains_no_execution_or_traversal_imports() -> None:
    source = (
        Path(__file__).resolve().parents[5]
        / "src/projectkoios/bootstrap/harness/task/context.py"
    ).read_text(encoding="utf-8")
    for forbidden in (
        "import subprocess",
        "from subprocess",
        "os.walk(",
        "GitClient",
        "pi-intercom list",
    ):
        assert forbidden not in source
