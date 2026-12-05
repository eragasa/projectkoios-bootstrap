"""Render configured Bootstrap documents through Project Koios families."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from projectkoios.architecture.docs.renderer import (
    ArchitectureDocumentRenderer,
)
from projectkoios.architecture.docs.validator import (
    ArchitectureDocumentValidator,
)
from projectkoios.docs.configuration import (
    DocumentFamily,
    DocumentFamilyConfiguration,
    DocumentFamilyName,
    DocumentType,
)
from projectkoios.docs.validator import JsonDocumentValidator
from projectkoios.tasks.docs.renderer import TasksDocumentRenderer
from projectkoios.tasks.docs.validator import TasksDocumentValidator

_CONFIGURATION_PATH = Path("specs/json/document-families/configuration.json")
_CONFIGURATION_SCHEMA_PATH = Path(
    "specs/json/document-families/schema/v0/schema.json"
)


class BootstrapDocumentRenderingCommand:
    """Render configured Bootstrap architecture and task documents.

    Parameters
    ----------
    repository_root
        Active Bootstrap checkout containing the configured source and output
        roots.
    """

    def __init__(self, *, repository_root: Path) -> None:
        """Store the canonical Bootstrap repository root.

        Parameters
        ----------
        repository_root
            Active checkout containing ``AGENTS.md`` and the configured
            document-family source.
        """
        root = repository_root.resolve(strict=True)
        if not (root / "AGENTS.md").is_file():
            raise ValueError("repository root lacks AGENTS.md")
        self._repository_root = root

    def action(self, *, argv: list[str] | None = None) -> int:
        """Render or check one configured family selection.

        Parameters
        ----------
        argv
            Optional command arguments excluding the executable name.

        Returns
        -------
        int
            Zero when writes succeed or generated output is current; one when
            check mode finds stale output.
        """
        arguments = self._parser().parse_args(argv)
        family = self._configuration().require(
            name=DocumentFamilyName.from_wire(arguments.family)
        )
        stale: list[Path] = []
        for source_path in self._source_paths(
            family=family,
            selected=arguments.source,
            all_sources=arguments.all,
        ):
            renderer = self._renderer(
                family=family,
                source_path=source_path,
            )
            if arguments.write:
                output_path = renderer.write()
                print(f"Wrote {output_path.relative_to(self._repository_root)}")
            elif not renderer.check():
                stale.append(source_path)
        if stale:
            for source_path in stale:
                print(
                    "Document rendering is stale: "
                    f"{source_path.relative_to(self._repository_root)}",
                    file=sys.stderr,
                )
            return 1
        if arguments.check:
            print(f"{family.name.to_wire()} document rendering is current.")
        return 0

    def _configuration(self) -> DocumentFamilyConfiguration:
        validated = JsonDocumentValidator(
            schema_path=self._repository_root / _CONFIGURATION_SCHEMA_PATH,
            source_path=self._repository_root / _CONFIGURATION_PATH,
        ).validate()
        return DocumentFamilyConfiguration.from_mapping(values=validated.values)

    def _renderer(
        self,
        *,
        family: DocumentFamily,
        source_path: Path,
    ) -> ArchitectureDocumentRenderer | TasksDocumentRenderer:
        if family.document_type is DocumentType.ARCHITECTURE:
            return ArchitectureDocumentRenderer(
                repository_root=self._repository_root,
                validator=ArchitectureDocumentValidator(
                    repository_root=self._repository_root,
                    family=family,
                    source_path=source_path,
                ),
            )
        if family.document_type is DocumentType.TASKS:
            return TasksDocumentRenderer(
                repository_root=self._repository_root,
                validator=TasksDocumentValidator(
                    repository_root=self._repository_root,
                    family=family,
                    source_path=source_path,
                ),
            )
        raise ValueError("Bootstrap configures only Architecture and Tasks")

    def _source_paths(
        self,
        *,
        family: DocumentFamily,
        selected: Path | None,
        all_sources: bool,
    ) -> tuple[Path, ...]:
        if all_sources:
            return family.source_paths(repository_root=self._repository_root)
        if selected is None:  # pragma: no cover - argparse owns this boundary
            raise ValueError("a document source is required")
        if not selected.is_absolute():
            selected = self._repository_root / selected
        return (selected,)

    @staticmethod
    def _parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(prog="render-documents")
        parser.add_argument(
            "--family",
            choices=[
                DocumentFamilyName.ARCHITECTURE.to_wire(),
                DocumentFamilyName.TASKS.to_wire(),
            ],
            required=True,
        )
        selection = parser.add_mutually_exclusive_group(required=True)
        selection.add_argument("--source", type=Path)
        selection.add_argument("--all", action="store_true")
        mode = parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--check", action="store_true")
        mode.add_argument("--write", action="store_true")
        return parser


def main(arguments: list[str] | None = None) -> int:
    """Run configured document rendering from the current checkout.

    Parameters
    ----------
    arguments
        Optional command arguments excluding the executable name.

    Returns
    -------
    int
        Command exit code.
    """
    return BootstrapDocumentRenderingCommand(repository_root=Path.cwd()).action(
        argv=arguments
    )


if __name__ == "__main__":
    raise SystemExit(main())
