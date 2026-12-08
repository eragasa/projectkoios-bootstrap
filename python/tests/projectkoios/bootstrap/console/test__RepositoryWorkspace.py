from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest
from projectkoios.bootstrap.console.workspace import (
    WORKSPACE_PUBLIC_SCHEMA,
    RepositoryWorkspaceConfiguration,
    RepositoryWorkspaceError,
    SingleRepositoryWorkspaceResolver,
    WorkspaceIdentity,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_WORKSPACE_ID = "ws_10db79a1fac9422da4c192e5d87954a5"


def _run(*arguments: str, cwd: Path | None = None) -> None:
    subprocess.run(
        list(arguments),
        cwd=cwd,
        check=True,
        stdin=subprocess.DEVNULL,
        capture_output=True,
    )


def _write_repository(root: Path) -> Path:
    root.mkdir()
    _run("git", "init", "-q", "-b", "main", str(root))
    config_path = (
        root / "typescript/apps/control/console/control-console.config.json"
    )
    config_path.parent.mkdir(parents=True)
    config_path.write_text(
        json.dumps(
            {
                "workspace": {
                    "id": _WORKSPACE_ID,
                    "label": "Project Koios Bootstrap",
                },
                "repository_root": "../../../..",
                "documents": {
                    "configuration_path": (
                        "specs/json/document-families/configuration.json"
                    )
                },
            }
        )
    )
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
    return config_path


def _commit(root: Path) -> None:
    _run("git", "config", "user.name", "Test", cwd=root)
    _run("git", "config", "user.email", "test@example.invalid", cwd=root)
    _run("git", "add", ".", cwd=root)
    _run("git", "commit", "-q", "-m", "Fixture", cwd=root)


def test__RepositoryWorkspaceConfiguration__load__resolves_one_scope(
    tmp_path: Path,
) -> None:
    config_path = _write_repository(tmp_path / "repository")
    home = tmp_path / "home"
    workspace = RepositoryWorkspaceConfiguration.load(
        config_path=config_path,
        environ={"HOME": str(home)},
    )

    assert workspace.identity == WorkspaceIdentity(
        workspace_id=_WORKSPACE_ID,
        label="Project Koios Bootstrap",
    )
    assert workspace.worktree.root == config_path.parents[4].resolve()
    assert workspace.git_scope_root == workspace.worktree.root
    assert workspace.task_configuration_path == (
        workspace.worktree.root
        / "specs/json/document-families/configuration.json"
    )
    assert (
        workspace.task_source_root
        == workspace.worktree.root / "specs/json/tasks"
    )
    assert workspace.task_output_root == workspace.worktree.root / "docs/tasks"
    assert workspace.task_schema_path == (
        workspace.worktree.root / "specs/json/tasks/schema/v0/schema.json"
    )
    assert workspace.pi_agent_root == home / ".pi/agent"
    assert workspace.pi_session_root == home / ".pi/agent/sessions"
    assert workspace.pi_session_directory == (
        home
        / ".pi/agent/sessions"
        / f"--{str(workspace.worktree.root).lstrip('/').replace('/', '-')}--"
    )
    assert workspace.shared_space_root == workspace.worktree.root
    assert workspace.public_mapping() == {
        "schema": WORKSPACE_PUBLIC_SCHEMA,
        "id": _WORKSPACE_ID,
        "label": "Project Koios Bootstrap",
    }
    assert str(workspace.worktree.root) not in json.dumps(
        workspace.public_mapping()
    )
    assert workspace.pi_peer_mapping() == {
        "schema": "projectkoios.bootstrap.pi-peer-workspace:1",
        "cwd": str(workspace.worktree.root),
        "piAgentDirectory": str(workspace.pi_agent_root),
        "piSessionDirectory": str(workspace.pi_session_directory),
    }
    assert (
        not {
            "taskConfigurationPath",
            "taskSourceRoot",
            "taskOutputRoot",
            "taskSchemaPath",
            "sharedSpaceRoot",
        }
        & workspace.pi_peer_mapping().keys()
    )


def test__SingleRepositoryWorkspaceResolver__returns_exact_context(
    tmp_path: Path,
) -> None:
    workspace = RepositoryWorkspaceConfiguration.load(
        config_path=_write_repository(tmp_path / "repository"),
        environ={"HOME": str(tmp_path / "home")},
    )
    resolver = SingleRepositoryWorkspaceResolver(workspace)

    assert resolver.resolve() is workspace
    assert resolver.resolve() is workspace


def test__WorkspaceIdentity__is_bounded_and_immutable() -> None:
    identity = WorkspaceIdentity(
        workspace_id=_WORKSPACE_ID,
        label="Project Koios Bootstrap",
    )

    with pytest.raises(FrozenInstanceError):
        identity.label = "changed"  # type: ignore[misc]
    with pytest.raises(RepositoryWorkspaceError, match="opaque ws_"):
        WorkspaceIdentity(workspace_id="projectkoios-bootstrap", label="label")
    with pytest.raises(RepositoryWorkspaceError, match="display text"):
        WorkspaceIdentity(workspace_id=_WORKSPACE_ID, label=" path\n")


def test__RepositoryWorkspaceConfiguration__rejects_non_worktree_root(
    tmp_path: Path,
) -> None:
    config_path = _write_repository(tmp_path / "repository")
    values = json.loads(config_path.read_text())
    values["repository_root"] = "../../../specs"
    config_path.write_text(json.dumps(values))

    with pytest.raises(
        RepositoryWorkspaceError, match="canonical Git worktree"
    ):
        RepositoryWorkspaceConfiguration.load(
            config_path=config_path,
            environ={"HOME": str(tmp_path / "home")},
        )


def test__RepositoryWorkspaceConfiguration__rejects_task_root_symlink_escape(
    tmp_path: Path,
) -> None:
    config_path = _write_repository(tmp_path / "repository")
    outside = tmp_path / "outside"
    outside.mkdir()
    source_root = config_path.parents[4] / "specs/json/tasks"
    shutil.rmtree(source_root)
    source_root.symlink_to(outside, target_is_directory=True)

    with pytest.raises(
        RepositoryWorkspaceError, match="Tasks source root escapes"
    ):
        RepositoryWorkspaceConfiguration.load(
            config_path=config_path,
            environ={"HOME": str(tmp_path / "home")},
        )


def test__RepositoryWorkspaceConfiguration__uses_explicit_pi_agent_root(
    tmp_path: Path,
) -> None:
    config_path = _write_repository(tmp_path / "repository")
    agent_root = tmp_path / "pi-agent"
    workspace = RepositoryWorkspaceConfiguration.load(
        config_path=config_path,
        environ={
            "HOME": str(tmp_path / "home"),
            "PI_CODING_AGENT_DIR": str(agent_root),
        },
    )

    assert workspace.pi_agent_root == agent_root
    assert workspace.pi_session_root == agent_root / "sessions"
    assert workspace.pi_session_directory.is_relative_to(
        workspace.pi_session_root
    )


def test__RepositoryWorkspaceConfiguration__rejects_relative_pi_agent_root(
    tmp_path: Path,
) -> None:
    config_path = _write_repository(tmp_path / "repository")

    with pytest.raises(RepositoryWorkspaceError, match="absolute path"):
        RepositoryWorkspaceConfiguration.load(
            config_path=config_path,
            environ={
                "HOME": str(tmp_path / "home"),
                "PI_CODING_AGENT_DIR": "relative/pi-agent",
            },
        )


def test__RepositoryWorkspaceConfiguration__rejects_duplicate_configuration_key(
    tmp_path: Path,
) -> None:
    config_path = _write_repository(tmp_path / "repository")
    config_path.write_text(
        '{"workspace":{"id":"'
        + _WORKSPACE_ID
        + '","label":"First","label":"Second"},'
        '"repository_root":"../../../..",'
        '"documents":{"configuration_path":'
        '"specs/json/document-families/configuration.json"}}'
    )

    with pytest.raises(RepositoryWorkspaceError, match="repeats field label"):
        RepositoryWorkspaceConfiguration.load(
            config_path=config_path,
            environ={"HOME": str(tmp_path / "home")},
        )


def test__RepositoryWorkspaceConfiguration__accepts_linked_worktree(
    tmp_path: Path,
) -> None:
    primary = tmp_path / "primary"
    _write_repository(primary)
    _commit(primary)
    linked = tmp_path / "linked"
    _run(
        "git", "worktree", "add", "-q", "-b", "linked", str(linked), cwd=primary
    )

    workspace = RepositoryWorkspaceConfiguration.load(
        config_path=(
            linked
            / "typescript/apps/control/console/control-console.config.json"
        ),
        environ={"HOME": str(tmp_path / "home")},
    )

    assert workspace.worktree.root == linked.resolve()
    assert (
        workspace.worktree.repository.common_directory
        == (primary / ".git").resolve()
    )
    assert workspace.shared_space_root == linked.resolve()
