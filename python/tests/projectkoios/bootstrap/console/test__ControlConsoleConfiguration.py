from __future__ import annotations

import json
from pathlib import Path

import jsonschema  # type: ignore[import-untyped]
from projectkoios.bootstrap.console.config import (
    ControlConsoleConfiguration,
    control_console_configuration_schema_bytes,
    control_console_peer_configuration_schema_bytes,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)
_CONFIGURATION_SCHEMA_PATH = (
    _REPOSITORY_ROOT
    / "specs/json/data-objects/bootstrap/control-console-configuration/"
    "schema/v1/schema.json"
)
_PEER_SCHEMA_PATH = (
    _REPOSITORY_ROOT / "specs/json/data-objects/bootstrap/"
    "control-console-peer-configuration/schema/v1/schema.json"
)


def test__ControlConsoleConfiguration__generated_schemas_are_current() -> None:
    assert (
        _CONFIGURATION_SCHEMA_PATH.read_bytes()
        == control_console_configuration_schema_bytes()
    )
    assert (
        _PEER_SCHEMA_PATH.read_bytes()
        == control_console_peer_configuration_schema_bytes()
    )


def test__ControlConsoleConfiguration__loads_nested_model_contract() -> None:
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    configuration = ControlConsoleConfiguration.load(
        source_path=_CONFIG_PATH,
        workspace=workspace,
    )

    assert configuration.repository_tools.application.enabled_names[0] == (
        "projectkoios_workspace"
    )
    assert configuration.repository_tools.content.max_read_lines == 1_000
    assert configuration.peer.pi_session.max_prompt_characters == 20_000
    assert (
        configuration.source_path.relative_to(
            workspace.worktree.root
        ).as_posix()
        in configuration.repository_tools.path_policy.protected_paths
    )


def test__ControlConsoleConfiguration__schemas_validate_both_records() -> None:
    workspace = RepositoryWorkspaceConfiguration.load(config_path=_CONFIG_PATH)
    configuration = ControlConsoleConfiguration.load(
        source_path=_CONFIG_PATH,
        workspace=workspace,
    )
    configuration_schema = json.loads(_CONFIGURATION_SCHEMA_PATH.read_bytes())
    peer_schema = json.loads(_PEER_SCHEMA_PATH.read_bytes())

    jsonschema.Draft202012Validator(configuration_schema).validate(
        json.loads(_CONFIG_PATH.read_bytes())
    )
    jsonschema.Draft202012Validator(peer_schema).validate(
        configuration.peer_transport_configuration().to_mapping()
    )
