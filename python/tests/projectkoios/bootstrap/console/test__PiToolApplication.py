from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import cast

import pytest
from projectkoios.bootstrap.console.tools import (
    JsonObject,
    PiToolError,
    WorkspacePiToolApplication,
)
from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
_CONFIG_PATH = (
    _REPOSITORY_ROOT
    / "typescript/apps/control/console/control-console.config.json"
)


def _application(*, maximum: int = 10_000) -> WorkspacePiToolApplication:
    return WorkspacePiToolApplication(
        workspace=RepositoryWorkspaceConfiguration.load(
            config_path=_CONFIG_PATH
        ),
        max_result_characters=maximum,
    )


def test__WorkspacePiToolApplication__returns_only_opaque_identity() -> None:
    result = _application().invoke(
        name="projectkoios_workspace",
        tool_call_id="call-1",
        arguments={},
        cancelled=threading.Event(),
    )

    content = cast(list[JsonObject], result["content"])
    identity = json.loads(cast(str, content[0]["text"]))
    assert identity["id"].startswith("ws_")
    assert "/Users/" not in json.dumps(result)


def test__WorkspacePiToolApplication__rejects_invalid_calls() -> None:
    application = _application()
    with pytest.raises(PiToolError, match="accepts no arguments"):
        application.invoke(
            name="projectkoios_workspace",
            tool_call_id="call-1",
            arguments={"path": "/tmp"},
            cancelled=threading.Event(),
        )
    cancelled = threading.Event()
    cancelled.set()
    with pytest.raises(PiToolError, match="cancelled"):
        application.invoke(
            name="projectkoios_workspace",
            tool_call_id="call-1",
            arguments={},
            cancelled=cancelled,
        )


def test__WorkspacePiToolApplication__bounds_results() -> None:
    with pytest.raises(PiToolError, match="exceeds"):
        _application(maximum=1).invoke(
            name="projectkoios_workspace",
            tool_call_id="call-1",
            arguments={},
            cancelled=threading.Event(),
        )
