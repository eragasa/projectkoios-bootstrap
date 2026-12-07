"""Exact-revision integration checks for the mothership Task family."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from types import SimpleNamespace

import pytest
from projectkoios.tasks import (
    ArchitectureTask,
    DevelopmentTask,
    ImplementationTask,
    Task,
)
from projectkoios.tasks.docs.index import (
    DevelopmentTask as DefiningDevelopmentTask,
)
from projectkoios.tasks.docs.index import TasksDocumentIndex

from projectkoios.bootstrap.adapters import task_family as task_family_module
from projectkoios.bootstrap.adapters.task_family import (
    MOTHERSHIP_REPOSITORY_URL,
    MOTHERSHIP_TASK_COMPATIBILITY_CONTRACT,
    MOTHERSHIP_TASK_FAMILY_REVISION,
    MothershipTaskFamilyBinding,
    MothershipTaskFamilyBindingError,
)


def test_binding_requires_and_exposes_the_reviewed_mothership_contract() -> (
    None
):
    binding = MothershipTaskFamilyBinding()

    assert binding.revision == MOTHERSHIP_TASK_FAMILY_REVISION
    assert (
        binding.compatibility_contract == MOTHERSHIP_TASK_COMPATIBILITY_CONTRACT
    )
    assert binding.task_types == (
        Task,
        DevelopmentTask,
        ArchitectureTask,
        ImplementationTask,
    )
    assert DevelopmentTask is DefiningDevelopmentTask
    assert all(
        task_type.__module__.startswith("projectkoios.tasks")
        for task_type in binding.task_types
    )


def test_binding_reconstructs_documents_with_mothership_semantics() -> None:
    repository_root = Path(__file__).resolve().parents[5]
    source = (
        repository_root / "specs/json/tasks/pi-agent-console-mvp.json"
    ).read_bytes()

    document = MothershipTaskFamilyBinding().document_from_json(source=source)

    assert isinstance(document, TasksDocumentIndex)
    assert document.document_id == "projectkoios.tasks.pi-agent-console-mvp"
    assert document.schema_version == 1
    assert document.tasks
    assert all(isinstance(task, DevelopmentTask) for task in document.tasks)


def test_python_and_typescript_declarations_share_the_exact_revision() -> None:
    repository_root = Path(__file__).resolve().parents[5]
    python_project = tomllib.loads(
        (repository_root / "python/pyproject.toml").read_text()
    )
    package = json.loads(
        (repository_root / "typescript/package.json").read_text()
    )
    package_lock = json.loads(
        (repository_root / "typescript/package-lock.json").read_text()
    )
    python_requirement = (
        "projectkoios @ "
        f"git+{MOTHERSHIP_REPOSITORY_URL}"
        f"@{MOTHERSHIP_TASK_FAMILY_REVISION}"
    )
    typescript_requirement = (
        f"git+{MOTHERSHIP_REPOSITORY_URL}#{MOTHERSHIP_TASK_FAMILY_REVISION}"
    )

    assert python_requirement in python_project["project"]["dependencies"]
    assert (
        package["dependencies"]["@projectkoios/tasks"] == typescript_requirement
    )
    assert (
        package_lock["packages"][""]["dependencies"]["@projectkoios/tasks"]
        == typescript_requirement
    )
    assert (
        package_lock["packages"]["node_modules/@projectkoios/tasks"]["resolved"]
        == typescript_requirement
    )


@pytest.mark.parametrize(
    ("direct_url", "message"),
    [
        (
            {"url": "https://example.invalid/projectkoios.git", "vcs_info": {}},
            "repository URL",
        ),
        (
            {
                "url": MOTHERSHIP_REPOSITORY_URL,
                "vcs_info": {
                    "vcs": "git",
                    "requested_revision": "0" * 40,
                    "commit_id": "0" * 40,
                },
            },
            "Git revision",
        ),
    ],
)
def test_binding_rejects_a_noncanonical_installation(
    monkeypatch: pytest.MonkeyPatch,
    direct_url: dict[str, object],
    message: str,
) -> None:
    metadata = SimpleNamespace(
        read_text=lambda name: (
            json.dumps(direct_url) if name == "direct_url.json" else None
        )
    )
    monkeypatch.setattr(
        task_family_module,
        "distribution",
        lambda name: metadata,
    )

    with pytest.raises(MothershipTaskFamilyBindingError, match=message):
        MothershipTaskFamilyBinding()
