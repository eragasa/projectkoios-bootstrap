"""Checks for current configured Bootstrap document rendering."""

from pathlib import Path

from projectkoios.bootstrap.documents.rendering import (
    BootstrapDocumentRenderingCommand,
)


def test__BootstrapDocumentRenderingCommand__action__current() -> None:
    """Configured task and architecture outputs remain byte-current."""
    repository_root = Path(__file__).resolve().parents[5]
    command = BootstrapDocumentRenderingCommand(repository_root=repository_root)

    assert command.action(argv=["--family", "Tasks", "--all", "--check"]) == 0
    assert (
        command.action(argv=["--family", "Architecture", "--all", "--check"])
        == 0
    )
