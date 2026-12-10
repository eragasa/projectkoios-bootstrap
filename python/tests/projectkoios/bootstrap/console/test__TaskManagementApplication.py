from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import pytest
from projectkoios.bootstrap.console import task_management as task_module
from projectkoios.bootstrap.console.task_management import (
    PythonTaskManagementApplication,
    TaskConflictError,
    TaskMutationError,
    TaskValidationError,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)
from projectkoios.docs.configuration import (
    DocumentFamilyConfiguration,
    DocumentFamilyName,
)
from projectkoios.docs.validator import JsonDocumentValidator
from projectkoios.tasks.docs.renderer import TasksDocumentRenderer
from projectkoios.tasks.docs.validator import TasksDocumentValidator

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_TASK_SCHEMA = _REPOSITORY_ROOT / "specs/json/tasks/schema/v0/schema.json"
_CONFIGURATION_SCHEMA = (
    _REPOSITORY_ROOT / "specs/json/document-families/schema/v0/schema.json"
)


@dataclass(frozen=True)
class TaskFixture:
    root: Path
    source: Path
    output: Path
    requirement: Path
    task_id: str
    application: PythonTaskManagementApplication


def _run(root: Path, *arguments: str) -> None:
    subprocess.run(
        ["git", "-C", str(root), *arguments],
        check=True,
        capture_output=True,
    )


def _task(
    task_id: str,
    *,
    inputs: list[str],
    outputs: list[str],
) -> dict[str, object]:
    return {
        "task_id": task_id,
        "title": task_id.replace("-", " ").title(),
        "objective": f"Deliver {task_id}.",
        "inputs": inputs,
        "outputs": outputs,
        "changes": [f"Change {task_id}."],
        "acceptance": [f"Accept {task_id}."],
        "non_goals": [f"Do not expand {task_id}."],
        "value": "coordination",
        "estimated_size": "small",
        "source_bindings": [
            {
                "source_id": "requirements-source",
                "source_label": "Fixture requirements",
            }
        ],
    }


def _fixture(tmp_path: Path) -> TaskFixture:
    root = (tmp_path / "repository").resolve()
    source_root = root / "specs/json/tasks"
    schema_path = source_root / "schema/v0/schema.json"
    configuration_path = (
        root / "specs/json/document-families/configuration.json"
    )
    configuration_schema = configuration_path.parent / "schema/v0/schema.json"
    output_root = root / "docs/tasks"
    source_root.mkdir(parents=True)
    schema_path.parent.mkdir(parents=True)
    configuration_path.parent.mkdir(parents=True, exist_ok=True)
    configuration_schema.parent.mkdir(parents=True)
    output_root.mkdir(parents=True)
    shutil.copyfile(_TASK_SCHEMA, schema_path)
    shutil.copyfile(_CONFIGURATION_SCHEMA, configuration_schema)
    configuration_path.write_text(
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
            },
            indent=2,
        )
        + "\n"
    )
    requirement = root / "requirements.md"
    requirement.write_text("Reviewed requirement.\n")
    requirement_bytes = requirement.read_bytes()
    source = source_root / "fixture.json"
    source.write_text(
        json.dumps(
            {
                "$schema": (
                    "https://projectkoios.com/specs/json/tasks/"
                    "schema/v0/schema.json"
                ),
                "schema_version": 1,
                "document_id": "projectkoios.tasks.fixture-console",
                "document_version": "0.1.0",
                "status": "Draft",
                "title": "Fixture console tasks",
                "purpose": "Exercise Python task management.",
                "source_materials": [
                    {
                        "source_id": "requirements-source",
                        "role": "requirements_source",
                        "repository_path": "requirements.md",
                        "sha256": hashlib.sha256(requirement_bytes).hexdigest(),
                        "byte_count": len(requirement_bytes),
                    }
                ],
                "tasks": [
                    _task(
                        "deliver-console",
                        inputs=["Reviewed requirement"],
                        outputs=["Delivered console"],
                    ),
                    _task(
                        "build-service",
                        inputs=["Reviewed requirement"],
                        outputs=["Python service"],
                    ),
                    _task(
                        "validate-service",
                        inputs=["Python service"],
                        outputs=["Validated service"],
                    ),
                ],
                "decomposition_edges": [
                    {
                        "parent_task_id": "deliver-console",
                        "child_task_id": "build-service",
                        "contribution": "Builds the service.",
                    },
                    {
                        "parent_task_id": "deliver-console",
                        "child_task_id": "validate-service",
                        "contribution": "Validates the service.",
                    },
                ],
                "dependency_edges": [
                    {
                        "prerequisite_task_id": "build-service",
                        "prerequisite_output": "Python service",
                        "dependent_task_id": "validate-service",
                        "dependent_input": "Python service",
                        "rationale": "Validation requires the service.",
                    }
                ],
            },
            indent=2,
        )
        + "\n"
    )
    control_config = root / "control-console.config.json"
    control_config.write_text(
        json.dumps(
            {
                "workspace": {
                    "id": "ws_0123456789abcdef0123456789abcdef",
                    "label": "Fixture repository",
                },
                "repository_root": ".",
                "documents": {
                    "configuration_path": (
                        "specs/json/document-families/configuration.json"
                    )
                },
            }
        )
    )
    _run(root, "init", "-q")
    _run(root, "config", "user.name", "Task Fixture")
    _run(root, "config", "user.email", "fixture@example.invalid")
    validated_configuration = JsonDocumentValidator(
        schema_path=configuration_schema,
        source_path=configuration_path,
    ).validate()
    family = DocumentFamilyConfiguration.from_mapping(
        values=validated_configuration.values
    ).require(name=DocumentFamilyName.TASKS)
    output = TasksDocumentRenderer(
        repository_root=root,
        validator=TasksDocumentValidator(
            repository_root=root,
            family=family,
            source_path=source,
        ),
    ).write()
    _run(root, "add", ".")
    _run(root, "commit", "-q", "-m", "fixture")
    workspace = RepositoryWorkspaceConfiguration.load(
        config_path=control_config,
        environ={
            "HOME": str(tmp_path),
            "PI_CODING_AGENT_DIR": str(tmp_path / "pi-agent"),
        },
    )
    application = PythonTaskManagementApplication(
        workspace=workspace,
        max_document_bytes=262_144,
        max_documents=16,
        max_diff_bytes=262_144,
    )
    return TaskFixture(
        root=root,
        source=source,
        output=output,
        requirement=requirement,
        task_id="projectkoios.tasks.fixture-console#build-service",
        application=application,
    )


def test__TaskManagementApplication__projects_compatible_catalog_and_graph(
    tmp_path: Path,
) -> None:
    fixture = _fixture(tmp_path)

    project = fixture.application.project()
    task = fixture.application.task(fixture.task_id)

    assert project["schema"] == "projectkoios.control.task-project:2"
    assert project["documents"] == [
        {
            "documentId": "projectkoios.tasks.fixture-console",
            "documentVersion": "0.1.0",
            "status": "Draft",
            "title": "Fixture console tasks",
            "purpose": "Exercise Python task management.",
            "sourcePath": "specs/json/tasks/fixture.json",
            "outputPath": "docs/tasks/fixture.md",
            "taskCount": 3,
        }
    ]
    dependencies = cast(dict[str, object], project["dependencies"])
    assert dependencies["cycles"] == []
    assert dependencies["topologicalOrder"] == [
        "projectkoios.tasks.fixture-console#build-service",
        "projectkoios.tasks.fixture-console#deliver-console",
        "projectkoios.tasks.fixture-console#validate-service",
    ]
    assert task["schema"] == "projectkoios.control.task:2"
    assert cast(dict[str, object], task["task"])["sourcePath"] == (
        "specs/json/tasks/fixture.json"
    )


def test__TaskManagementApplication__edits_json_renders_and_returns_git_review(
    tmp_path: Path,
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Build the Python service"

    result = fixture.application.edit_task(
        task_id=fixture.task_id,
        source_digest=cast(str, editable["sourceDigest"]),
        task=task,
    )

    assert result["schema"] == "projectkoios.control.task-edit-result:1"
    assert result["changed"] is True
    source = json.loads(fixture.source.read_text())
    assert source["tasks"][1]["title"] == "Build the Python service"
    assert "Build the Python service" in fixture.output.read_text()
    review = cast(dict[str, object], result["git"])
    assert review["paths"] == [
        "specs/json/tasks/fixture.json",
        "docs/tasks/fixture.md",
    ]
    assert review["diffTruncated"] is False
    assert "Build the Python service" in cast(str, review["diff"])
    assert {
        entry["path"] for entry in cast(list[dict[str, str]], review["status"])
    } == {
        "docs/tasks/fixture.md",
        "specs/json/tasks/fixture.json",
    }


def test__TaskManagementApplication__rejects_bad_edit_without_write(
    tmp_path: Path,
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()
    task = cast(dict[str, object], editable["task"])

    with pytest.raises(TaskConflictError, match="reload before editing"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest="0" * 64,
            task=task,
        )
    invalid = dict(task)
    invalid["nonGoals"] = []
    with pytest.raises(TaskValidationError, match="task edit is invalid"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=invalid,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output
    assert (
        subprocess.run(
            ["git", "-C", str(fixture.root), "status", "--porcelain"],
            check=True,
            capture_output=True,
        ).stdout
        == b""
    )


def test__TaskManagementApplication__rejects_missing_source_or_output_symlink(
    tmp_path: Path,
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    fixture.requirement.unlink()

    with pytest.raises(TaskValidationError, match="validation failed"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    fixture.requirement.write_text("Reviewed requirement.\n")
    outside = tmp_path / "outside.md"
    outside.write_text("outside\n")
    fixture.output.unlink()
    fixture.output.symlink_to(outside)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    with pytest.raises(TaskValidationError, match="rendering failed"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )
    assert outside.read_text() == "outside\n"


def test__TaskManagementApplication__render_failure_does_not_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()

    def fail_render(_renderer):
        raise ValueError("fixture render failure")

    monkeypatch.setattr(
        TasksDocumentRenderer, "validated_rendering", fail_render
    )
    with pytest.raises(TaskValidationError, match="rendering failed"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output


def test__TaskManagementApplication__revalidates_evidence_before_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()
    real_render = TasksDocumentRenderer.validated_rendering

    def change_evidence(
        renderer: TasksDocumentRenderer,
    ) -> tuple[Path, bytes]:
        rendered = real_render(renderer)
        fixture.requirement.write_text("Changed requirement.\n")
        return rendered

    monkeypatch.setattr(
        TasksDocumentRenderer, "validated_rendering", change_evidence
    )
    with pytest.raises(TaskValidationError, match="validation failed"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output


def test__TaskManagementApplication__rejects_oversized_rendered_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()

    def oversized_render(_renderer: object) -> tuple[Path, bytes]:
        return fixture.output, b"x" * 262_145

    monkeypatch.setattr(
        TasksDocumentRenderer, "validated_rendering", oversized_render
    )
    with pytest.raises(
        TaskValidationError,
        match="rendered task document exceeds byte limit",
    ):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output


def test__TaskManagementApplication__rolls_back_failed_pair_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()
    real_replace = os.replace
    calls = 0

    def fail_second(
        source: str | Path,
        target: str | Path,
        *,
        src_dir_fd: int | None = None,
        dst_dir_fd: int | None = None,
    ) -> None:
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("fixture replacement failure")
        real_replace(
            source,
            target,
            src_dir_fd=src_dir_fd,
            dst_dir_fd=dst_dir_fd,
        )

    monkeypatch.setattr(task_module.os, "replace", fail_second)
    with pytest.raises(TaskMutationError, match="could not be written"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output


def test__TaskManagementApplication__rejects_special_output_file(
    tmp_path: Path,
) -> None:
    fixture = _fixture(tmp_path)
    if not hasattr(os, "mkfifo"):
        pytest.skip("FIFO creation is unavailable")
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    fixture.output.unlink()
    os.mkfifo(fixture.output)

    with pytest.raises(TaskValidationError, match="regular file"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )


def test__TaskManagementApplication__rejects_cross_document_evidence_staleness(
    tmp_path: Path,
) -> None:
    fixture = _fixture(tmp_path)
    source_bytes = fixture.source.read_bytes()
    dependent_source = fixture.source.parent / "dependent.json"
    dependent_tasks = [
        _task(
            "consume-task-document",
            inputs=["Reviewed task document"],
            outputs=["Dependent evidence"],
        ),
        _task(
            "inspect-task-document",
            inputs=["Reviewed task document"],
            outputs=["Inspected task document"],
        ),
        _task(
            "validate-task-document",
            inputs=["Inspected task document"],
            outputs=["Validated task document"],
        ),
    ]
    for dependent_task in dependent_tasks:
        dependent_task["source_bindings"] = [
            {
                "source_id": "upstream-task-document",
                "source_label": "Reviewed task document",
            }
        ]
    dependent_source.write_text(
        json.dumps(
            {
                "$schema": (
                    "https://projectkoios.com/specs/json/tasks/"
                    "schema/v0/schema.json"
                ),
                "schema_version": 1,
                "document_id": "projectkoios.tasks.dependent-fixture",
                "document_version": "0.1.0",
                "status": "Draft",
                "title": "Dependent fixture tasks",
                "purpose": "Retain evidence for another task document.",
                "source_materials": [
                    {
                        "source_id": "upstream-task-document",
                        "role": "requirements_source",
                        "repository_path": "specs/json/tasks/fixture.json",
                        "sha256": hashlib.sha256(source_bytes).hexdigest(),
                        "byte_count": len(source_bytes),
                    }
                ],
                "tasks": dependent_tasks,
                "decomposition_edges": [
                    {
                        "parent_task_id": "consume-task-document",
                        "child_task_id": "inspect-task-document",
                        "contribution": "Inspects the source.",
                    },
                    {
                        "parent_task_id": "consume-task-document",
                        "child_task_id": "validate-task-document",
                        "contribution": "Validates the source.",
                    },
                ],
                "dependency_edges": [
                    {
                        "prerequisite_task_id": "inspect-task-document",
                        "prerequisite_output": "Inspected task document",
                        "dependent_task_id": "validate-task-document",
                        "dependent_input": "Inspected task document",
                        "rationale": "Validation follows inspection.",
                    }
                ],
            },
            indent=2,
        )
        + "\n"
    )
    configuration_path = (
        fixture.root / "specs/json/document-families/configuration.json"
    )
    configuration_schema = configuration_path.parent / "schema/v0/schema.json"
    validated_configuration = JsonDocumentValidator(
        schema_path=configuration_schema,
        source_path=configuration_path,
    ).validate()
    family = DocumentFamilyConfiguration.from_mapping(
        values=validated_configuration.values
    ).require(name=DocumentFamilyName.TASKS)
    TasksDocumentRenderer(
        repository_root=fixture.root,
        validator=TasksDocumentValidator(
            repository_root=fixture.root,
            family=family,
            source_path=dependent_source,
        ),
    ).write()
    _run(fixture.root, "add", ".")
    _run(fixture.root, "commit", "-q", "-m", "dependent evidence")
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed evidence source"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()

    with pytest.raises(
        TaskValidationError,
        match="invalidate source material evidence",
    ):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output


def test__TaskManagementApplication__disables_repository_textconv(
    tmp_path: Path,
) -> None:
    fixture = _fixture(tmp_path)
    sentinel = tmp_path / "textconv-invoked"
    driver = tmp_path / "textconv-driver.sh"
    driver.write_text(
        f"#!/bin/sh\nprintf invoked > '{sentinel}'\nexec /bin/cat \"$1\"\n"
    )
    driver.chmod(0o755)
    (fixture.root / ".gitattributes").write_text("*.json diff=sentinel\n")
    _run(fixture.root, "config", "diff.sentinel.textconv", str(driver))
    _run(fixture.root, "add", ".gitattributes")
    _run(fixture.root, "commit", "-q", "-m", "textconv fixture")
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed without textconv"

    fixture.application.edit_task(
        task_id=fixture.task_id,
        source_digest=cast(str, editable["sourceDigest"]),
        task=task,
    )

    assert not sentinel.exists()


@pytest.mark.parametrize("parent_kind", ("source", "output"))
def test__TaskManagementApplication__rejects_parent_directory_swap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    parent_kind: str,
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()
    parent = (
        fixture.source.parent
        if parent_kind == "source"
        else fixture.output.parent
    )
    held = parent.with_name(f"{parent.name}-held")
    outside = tmp_path / "outside"
    outside.mkdir()
    real_temporary = PythonTaskManagementApplication._temporary_file_at
    calls = 0

    def swap_after_temporary_files(
        *,
        directory: int,
        target_name: str,
        payload: bytes,
        mode: int,
    ) -> tuple[str, tuple[int, int]]:
        nonlocal calls
        result = real_temporary(
            directory=directory,
            target_name=target_name,
            payload=payload,
            mode=mode,
        )
        calls += 1
        if calls == 2:
            parent.rename(held)
            parent.symlink_to(outside, target_is_directory=True)
        return result

    monkeypatch.setattr(
        PythonTaskManagementApplication,
        "_temporary_file_at",
        staticmethod(swap_after_temporary_files),
    )
    try:
        with pytest.raises(TaskConflictError, match="parent changed"):
            fixture.application.edit_task(
                task_id=fixture.task_id,
                source_digest=cast(str, editable["sourceDigest"]),
                task=task,
            )
    finally:
        if parent.is_symlink():
            parent.unlink()
        if held.exists():
            held.rename(parent)

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output
    assert list(outside.iterdir()) == []


def test__TaskManagementApplication__rechecks_digest_after_temporary_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_output = fixture.output.read_bytes()
    external_source = b'{"external": "change"}\n'
    real_temporary = PythonTaskManagementApplication._temporary_file_at
    calls = 0

    def change_source_after_temporary_files(
        *,
        directory: int,
        target_name: str,
        payload: bytes,
        mode: int,
    ) -> tuple[str, tuple[int, int]]:
        nonlocal calls
        result = real_temporary(
            directory=directory,
            target_name=target_name,
            payload=payload,
            mode=mode,
        )
        calls += 1
        if calls == 2:
            fixture.source.write_bytes(external_source)
        return result

    monkeypatch.setattr(
        PythonTaskManagementApplication,
        "_temporary_file_at",
        staticmethod(change_source_after_temporary_files),
    )

    with pytest.raises(TaskConflictError, match="task source changed"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == external_source
    assert fixture.output.read_bytes() == original_output


def test__TaskManagementApplication__rolls_back_git_review_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()

    def fail_git_review(*_arguments: object, **_keywords: object) -> object:
        raise task_module.GitCommandError("injected Git failure")

    monkeypatch.setattr(task_module.GitClient, "run", fail_git_review)

    with pytest.raises(TaskMutationError, match="Git review"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output


def test__TaskManagementApplication__rolls_back_refresh_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixture = _fixture(tmp_path)
    editable = fixture.application.editable_task(fixture.task_id)
    task = cast(dict[str, object], editable["task"])
    task["title"] = "Changed"
    original_source = fixture.source.read_bytes()
    original_output = fixture.output.read_bytes()
    real_load = PythonTaskManagementApplication._load_project
    calls = 0

    def fail_post_write_load(
        application: PythonTaskManagementApplication,
    ) -> object:
        nonlocal calls
        calls += 1
        if calls == 3:
            raise TaskValidationError("injected refresh failure")
        return real_load(application)

    monkeypatch.setattr(
        PythonTaskManagementApplication,
        "_load_project",
        fail_post_write_load,
    )

    with pytest.raises(TaskValidationError, match="refresh failure"):
        fixture.application.edit_task(
            task_id=fixture.task_id,
            source_digest=cast(str, editable["sourceDigest"]),
            task=task,
        )

    assert fixture.source.read_bytes() == original_source
    assert fixture.output.read_bytes() == original_output
