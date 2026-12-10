from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import threading
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from projectkoios.bootstrap.console.config import (
    ControlConsoleConfigurationError,
    ControlConsoleRepositoryToolConfiguration,
    PiToolResultConfiguration,
    RepositoryContentConfiguration,
    RepositoryFilesystemConfiguration,
    RepositoryGitEvidenceConfiguration,
    RepositoryMutationConfiguration,
    RepositoryPathPolicyConfiguration,
    RepositoryToolApplicationConfiguration,
)
from projectkoios.bootstrap.console.repository_tools import (
    JsonObject,
    PiToolError,
    RepositoryPiToolApplication,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceContext,
    WorkspaceIdentity,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
)


def _git(root: Path, *arguments: str) -> None:
    subprocess.run(
        ("git", *arguments),
        cwd=root,
        check=True,
        capture_output=True,
        env={
            "PATH": os.environ["PATH"],
            "HOME": str(root / ".home"),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
        },
    )


def _workspace(tmp_path: Path) -> RepositoryWorkspaceContext:
    root = tmp_path / "repository"
    root.mkdir()
    (root / ".home").mkdir()
    _git(root, "init", "--initial-branch=main")
    _git(root, "config", "user.name", "Tool Test")
    _git(root, "config", "user.email", "tool@example.invalid")
    (root / "source.txt").write_text(
        "alpha\nbeta\nalpha beta\n", encoding="utf-8"
    )
    (root / "nested").mkdir()
    (root / "nested/search.txt").write_text("Needle here\n", encoding="utf-8")
    (root / "specs/json/tasks").mkdir(parents=True)
    (root / "specs/json/architecture").mkdir(parents=True)
    (root / "specs/json/document-families").mkdir(parents=True)
    task_configuration = (
        root / "specs/json/document-families/configuration.json"
    )
    task_configuration.write_text("{}\n", encoding="utf-8")
    task_schema = root / "specs/json/tasks/schema.json"
    task_schema.write_text("{}\n", encoding="utf-8")
    (root / "docs/tasks").mkdir(parents=True)
    _git(root, "add", ".")
    _git(root, "commit", "-m", "fixture")
    pi_agent = tmp_path / "pi"
    pi_sessions = pi_agent / "sessions"
    safe_cwd = re.sub(r"[/\\:]", "-", str(root.resolve()).lstrip("/\\"))
    pi_directory = pi_sessions / f"--{safe_cwd}--"
    return RepositoryWorkspaceContext(
        identity=WorkspaceIdentity(
            workspace_id="ws_0123456789abcdef0123456789abcdef",
            label="Fixture",
        ),
        worktree=GitRepositoryWorktree.from_canonical_worktree_root(
            root.resolve(strict=True)
        ),
        task_configuration_path=task_configuration.resolve(strict=True),
        task_source_root=(root / "specs/json/tasks").resolve(strict=True),
        task_output_root=(root / "docs/tasks").resolve(strict=True),
        task_schema_path=task_schema.resolve(strict=True),
        pi_agent_root=pi_agent.resolve(strict=False),
        pi_session_root=pi_sessions.resolve(strict=False),
        pi_session_directory=pi_directory.resolve(strict=False),
        shared_space_root=root.resolve(strict=True),
    )


def _limits(
    *,
    result: int = 100_000,
    file_bytes: int = 1_048_576,
    write_bytes: int = 1_048_576,
) -> ControlConsoleRepositoryToolConfiguration:
    return ControlConsoleRepositoryToolConfiguration(
        application=RepositoryToolApplicationConfiguration(
            enabled_names=(
                "projectkoios_workspace",
                "projectkoios_read_file",
                "projectkoios_search",
                "projectkoios_edit_file",
                "projectkoios_write_file",
                "projectkoios_git_status",
                "projectkoios_git_diff",
            ),
            max_tool_call_id_characters=256,
        ),
        path_policy=RepositoryPathPolicyConfiguration(
            max_path_characters=1_024,
            sensitive_names=(
                ".env",
                ".git",
                ".netrc",
                ".npmrc",
                ".pypirc",
                "credentials",
                "credentials.json",
                "id_dsa",
                "id_ed25519",
                "id_rsa",
            ),
            sensitive_name_prefixes=(".env.",),
            sensitive_suffixes=(".key", ".p12", ".pem", ".pfx"),
            protected_basenames=("agents.md",),
            protected_prefixes=(
                "docs/architecture",
                "docs/tasks",
                "specs/json/architecture",
                "specs/json/document-families",
                "specs/json/tasks",
            ),
            protected_paths=(
                "typescript/apps/control/console/control-console.config.json",
            ),
        ),
        filesystem=RepositoryFilesystemConfiguration(
            max_file_bytes=file_bytes,
            temporary_file_attempts=128,
            skip_directories=(
                ".git",
                ".venv",
                "node_modules",
                "dist",
                "__pycache__",
            ),
        ),
        content=RepositoryContentConfiguration(
            max_search_files=100,
            max_search_results=20,
            default_search_results=10,
            max_query_characters=256,
            max_search_line_characters=500,
            search_context_characters=100,
            max_read_lines=100,
            default_read_lines=50,
        ),
        mutation=RepositoryMutationConfiguration(max_write_bytes=write_bytes),
        git_evidence=RepositoryGitEvidenceConfiguration(
            max_stdout_bytes=262_144,
            max_stderr_bytes=65_536,
            max_status_entries=2_000,
            max_diff_paths=16,
            timeout_seconds=5,
        ),
        results=PiToolResultConfiguration(max_characters=result),
    )


@pytest.fixture
def application(
    tmp_path: Path,
) -> Iterator[tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext]]:
    workspace = _workspace(tmp_path)
    value = RepositoryPiToolApplication(
        workspace=workspace,
        configuration=_limits(),
    )
    try:
        yield value, workspace
    finally:
        value.close()


def _invoke(
    application: RepositoryPiToolApplication,
    name: str,
    arguments: JsonObject,
    *,
    cancelled: threading.Event | None = None,
) -> JsonObject:
    return application.invoke(
        name=name,
        tool_call_id="call-1",
        arguments=arguments,
        cancelled=cancelled or threading.Event(),
    )


def _data(result: JsonObject) -> JsonObject:
    details = cast(JsonObject, result["details"])
    return cast(JsonObject, details["data"])


def test__RepositoryToolConfiguration__rejects_unsupported_tool() -> None:
    configuration = _limits()
    with pytest.raises(
        ControlConsoleConfigurationError, match="unsupported repository tool"
    ):
        replace(
            configuration,
            application=replace(
                configuration.application,
                enabled_names=("projectkoios_shell",),
            ),
        )


def test__RepositoryPiToolApplication__uses_per_repository_configuration(
    tmp_path: Path,
) -> None:
    workspace = _workspace(tmp_path)
    configuration = _limits()
    application = RepositoryPiToolApplication(
        workspace=workspace,
        configuration=replace(
            configuration,
            application=replace(
                configuration.application,
                enabled_names=("projectkoios_workspace",),
            ),
            path_policy=replace(
                configuration.path_policy,
                protected_prefixes=("custom/authority",),
            ),
        ),
    )
    try:
        assert application.tool_names() == ("projectkoios_workspace",)
        with pytest.raises(PiToolError, match="not enabled"):
            application.invoke(
                name="projectkoios_read_file",
                tool_call_id="configured-tool",
                arguments={"path": "README.md"},
                cancelled=threading.Event(),
            )
    finally:
        application.close()


def test__RepositoryPiToolApplication__leases_only_writable_configurations(
    tmp_path: Path,
) -> None:
    workspace = _workspace(tmp_path)
    configuration = _limits()
    read_only = RepositoryPiToolApplication(
        workspace=workspace,
        configuration=replace(
            configuration,
            application=replace(
                configuration.application,
                enabled_names=(
                    "projectkoios_workspace",
                    "projectkoios_read_file",
                ),
            ),
        ),
    )
    writable = RepositoryPiToolApplication(
        workspace=workspace,
        configuration=configuration,
    )
    writable.close()
    read_only.close()


def test__RepositoryPiToolApplication__returns_only_opaque_identity(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
) -> None:
    tools, _workspace_value = application
    result = _invoke(tools, "projectkoios_workspace", {})

    content = cast(list[JsonObject], result["content"])
    projection = json.loads(cast(str, content[0]["text"]))
    assert projection["data"]["id"].startswith("ws_")
    assert str(Path.home()) not in json.dumps(result)


def test__RepositoryPiToolApplication__reads_and_searches_contained_text(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
) -> None:
    tools, _workspace_value = application

    read = _data(
        _invoke(
            tools,
            "projectkoios_read_file",
            {"path": "source.txt", "startLine": 2, "maxLines": 1},
        )
    )
    search = _data(
        _invoke(
            tools,
            "projectkoios_search",
            {"query": "needle", "caseSensitive": False},
        )
    )

    assert read["text"] == "beta\n"
    assert (
        read["sha256"]
        == hashlib.sha256(b"alpha\nbeta\nalpha beta\n").hexdigest()
    )
    assert search["results"] == [
        {
            "path": "nested/search.txt",
            "line": 1,
            "column": 1,
            "textStartColumn": 1,
            "text": "Needle here",
        }
    ]


def test__RepositoryPiToolApplication__exact_edits_and_reports_git_evidence(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
) -> None:
    tools, workspace = application
    source = (workspace.worktree.root / "source.txt").read_bytes()
    digest = hashlib.sha256(source).hexdigest()

    edited = _data(
        _invoke(
            tools,
            "projectkoios_edit_file",
            {
                "path": "source.txt",
                "expectedSha256": digest,
                "oldText": "alpha\nbeta\nalpha beta\n",
                "newText": "alpha\ngamma\nalpha beta\n",
            },
        )
    )
    status = _data(_invoke(tools, "projectkoios_git_status", {}))
    diff = _data(
        _invoke(
            tools,
            "projectkoios_git_diff",
            {"paths": ["source.txt"]},
        )
    )

    assert edited["created"] is False
    assert (workspace.worktree.root / "source.txt").read_text(
        encoding="utf-8"
    ) == "alpha\ngamma\nalpha beta\n"
    assert {"path": "source.txt", "code": " M"} in cast(
        list[JsonObject], status["entries"]
    )
    assert "-beta" in cast(str, diff["diff"])
    assert "+gamma" in cast(str, diff["diff"])
    with pytest.raises(PiToolError, match="changed"):
        _invoke(
            tools,
            "projectkoios_edit_file",
            {
                "path": "source.txt",
                "expectedSha256": digest,
                "oldText": "gamma",
                "newText": "delta",
            },
        )

    outside = workspace.worktree.root.parent / "outside-worktree"
    outside.mkdir()
    (outside / "source.txt").write_text("outside secret\n", encoding="utf-8")
    _git(
        workspace.worktree.root,
        "config",
        "core.worktree",
        str(outside),
    )
    pinned = _data(
        _invoke(
            tools,
            "projectkoios_git_diff",
            {"paths": ["source.txt"]},
        )
    )
    pinned_diff = cast(str, pinned["diff"])
    assert "outside secret" not in pinned_diff
    assert "+gamma" in pinned_diff


def test__RepositoryPiToolApplication__rejects_changed_git_scope(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
) -> None:
    tools, workspace = application
    marker = workspace.worktree.root / ".git"
    backup = workspace.worktree.root / ".git-original"
    marker.rename(backup)
    marker.symlink_to(backup, target_is_directory=True)
    try:
        with pytest.raises(PiToolError, match="Git scope changed"):
            _invoke(tools, "projectkoios_git_status", {})
    finally:
        marker.unlink()
        backup.rename(marker)


def test__RepositoryPiToolApplication__creates_and_digest_replaces_files(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
) -> None:
    tools, workspace = application

    created = _data(
        _invoke(
            tools,
            "projectkoios_write_file",
            {"path": "nested/new.txt", "content": "created\n"},
        )
    )
    replaced = _data(
        _invoke(
            tools,
            "projectkoios_write_file",
            {
                "path": "nested/new.txt",
                "content": "replaced\n",
                "expectedSha256": created["sha256"],
            },
        )
    )

    assert created["created"] is True
    assert replaced["created"] is False
    assert (workspace.worktree.root / "nested/new.txt").read_text(
        encoding="utf-8"
    ) == "replaced\n"
    with pytest.raises(PiToolError, match="changed"):
        _invoke(
            tools,
            "projectkoios_write_file",
            {"path": "nested/new.txt", "content": "blind overwrite\n"},
        )


def test__RepositoryPiToolApplication__rejects_unsafe_and_authority_paths(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
    tmp_path: Path,
) -> None:
    tools, workspace = application
    outside = tmp_path / "outside.txt"
    outside.write_text("secret\n", encoding="utf-8")
    (workspace.worktree.root / "link.txt").symlink_to(outside)
    (workspace.worktree.root / "link-directory").symlink_to(tmp_path)
    os.mkfifo(workspace.worktree.root / "fifo")

    for path in (
        "../outside.txt",
        "/tmp/outside.txt",
        "C:/outside.txt",
        "link.txt",
        "fifo",
        ".env",
    ):
        with pytest.raises(PiToolError):
            _invoke(tools, "projectkoios_read_file", {"path": path})
    with pytest.raises(PiToolError):
        _invoke(
            tools,
            "projectkoios_search",
            {"path": "link-directory", "query": "secret"},
        )
    with pytest.raises(PiToolError):
        _invoke(
            tools,
            "projectkoios_git_diff",
            {"paths": ["link.txt"]},
        )
    for protected in (
        "specs/json/tasks/new.json",
        "SPECS/JSON/TASKS/new.json",
        "docs/tasks/new.md",
        "typescript/apps/control/console/control-console.config.json",
    ):
        with pytest.raises(PiToolError, match="protected"):
            _invoke(
                tools,
                "projectkoios_write_file",
                {"path": protected, "content": "{}\n"},
            )
    with pytest.raises(PiToolError, match="protected"):
        _invoke(
            tools,
            "projectkoios_write_file",
            {"path": "AGENTS.md", "content": "changed\n"},
        )


def test__RepositoryPiToolApplication__enforces_one_writer_and_cancellation(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
) -> None:
    tools, workspace = application
    with pytest.raises(PiToolError, match="writable agent"):
        RepositoryPiToolApplication(
            workspace=workspace,
            configuration=_limits(),
        )
    cancelled = threading.Event()
    cancelled.set()
    with pytest.raises(PiToolError, match="cancelled"):
        _invoke(
            tools,
            "projectkoios_write_file",
            {"path": "cancelled.txt", "content": "must not exist\n"},
            cancelled=cancelled,
        )
    assert not (workspace.worktree.root / "cancelled.txt").exists()


def test__RepositoryPiToolApplication__rejects_invalid_calls_and_bounds_results(
    application: tuple[RepositoryPiToolApplication, RepositoryWorkspaceContext],
) -> None:
    tools, workspace = application
    with pytest.raises(PiToolError, match="arguments"):
        _invoke(tools, "projectkoios_workspace", {"path": "source.txt"})
    tools.close()
    bounded = RepositoryPiToolApplication(
        workspace=workspace,
        configuration=_limits(result=1, file_bytes=10, write_bytes=10),
    )
    try:
        with pytest.raises(PiToolError, match="exceeds"):
            _invoke(bounded, "projectkoios_workspace", {})
        with pytest.raises(PiToolError, match="exceeds"):
            _invoke(
                bounded,
                "projectkoios_read_file",
                {"path": "source.txt"},
            )
        with pytest.raises(PiToolError, match="exceeds"):
            _invoke(
                bounded,
                "projectkoios_write_file",
                {"path": "result-too-small.txt", "content": "ok\n"},
            )
        assert not (workspace.worktree.root / "result-too-small.txt").exists()
        with pytest.raises(PiToolError, match="exceeds"):
            _invoke(
                bounded,
                "projectkoios_write_file",
                {"path": "too-large.txt", "content": "01234567890"},
            )
        assert not (workspace.worktree.root / "too-large.txt").exists()
    finally:
        bounded.close()
