"""Independent contracts for Bootstrap component-architecture topology."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from projectkoios.bootstrap.documents.topology import (
    ArchitectureTopologyRequest,
    ArchitectureTopologyResult,
    BootstrapArchitectureTopologyValidator,
)
from projectkoios.docs.configuration import (
    DocumentFamily,
    DocumentFamilyConfiguration,
    DocumentFamilyName,
)
from projectkoios.docs.validator import JsonDocumentValidator


@pytest.fixture
def repository_root(pytestconfig: pytest.Config) -> Path:
    """Return the checkout selected by the maintained Pytest invocation.

    Parameters
    ----------
    pytestconfig
        Active Pytest configuration owning the repository root path.

    Returns
    -------
    Path
        Canonical Bootstrap repository root.
    """
    configured_root = Path(pytestconfig.rootpath).resolve(strict=True)
    repository = (
        configured_root
        if (configured_root / "AGENTS.md").is_file()
        else configured_root.parent
    )
    if not (repository / "AGENTS.md").is_file():
        raise ValueError("Pytest root does not identify the Bootstrap checkout")
    return repository


class TestBootstrapArchitectureTopology:
    """Own path, authority, mirroring, content, and link-integrity evidence."""

    def test__validation__current_repository__accepts(
        self,
        *,
        repository_root: Path,
    ) -> None:
        """Accept the complete migrated Bootstrap Architecture tree.

        Parameters
        ----------
        repository_root
            Canonical active Bootstrap checkout supplied by the local fixture.
        """
        result: ArchitectureTopologyResult = (
            BootstrapArchitectureTopologyValidator().action(
                request=ArchitectureTopologyRequest(
                    repository=repository_root,
                )
            )
        )

        assert result.passed
        assert result.findings == ()
        assert len(result.source_paths) == 28
        assert len(result.generated_output_paths) == 28
        assert not any(
            "/src/python/" in path or "/src/typescript/" in path
            for path in result.source_paths
        )

    def test__rendering_context__optional_named_leaves__mirrors(
        self,
        *,
        repository_root: Path,
    ) -> None:
        """Mirror parent, concern, and language-specific source paths.

        Parameters
        ----------
        repository_root
            Canonical active Bootstrap checkout supplied by the local fixture.

        Notes
        -----
        Expected paths are the reviewed Bootstrap topology contract. The
        configured Project Koios family performs public path derivation; no
        generated output or implementation constant supplies the oracle.
        """
        validated = JsonDocumentValidator(
            schema_path=(
                repository_root
                / "specs/json/document-families/schema/v0/schema.json"
            ),
            source_path=(
                repository_root
                / "specs/json/document-families/configuration.json"
            ),
        ).validate()
        family: DocumentFamily = DocumentFamilyConfiguration.from_mapping(
            values=validated.values
        ).require(name=DocumentFamilyName.ARCHITECTURE)
        component = Path(
            "projectkoios/bootstrap/console/workspace/"
            "RepositoryWorkspaceContext"
        )
        relative_sources = (
            component / "index.json",
            component / "schematics.json",
            component / "implementation.json",
            component / "numerics.json",
            component / "scientifics.json",
            component / "python/index.json",
            component / "python/implementation.json",
            component / "typescript/index.json",
            component / "typescript/implementation.json",
        )

        actual = {
            source.as_posix(): family.rendering_context(
                repository_root=repository_root,
                source_path=(
                    repository_root / "specs/json/architecture" / source
                ),
            ).output_path
            for source in relative_sources
        }
        source_prefix = (
            "projectkoios/bootstrap/console/workspace/"
            "RepositoryWorkspaceContext/"
        )
        output_prefix = (
            "docs/architecture/projectkoios/bootstrap/console/workspace/"
            "RepositoryWorkspaceContext/"
        )
        expected = {
            source_prefix + "index.json": output_prefix + "index.md",
            source_prefix + "schematics.json": (
                output_prefix + "schematics.md"
            ),
            source_prefix + "implementation.json": (
                output_prefix + "implementation.md"
            ),
            source_prefix + "numerics.json": output_prefix + "numerics.md",
            source_prefix + "scientifics.json": (
                output_prefix + "scientifics.md"
            ),
            source_prefix + "python/index.json": (
                output_prefix + "python/index.md"
            ),
            source_prefix + "python/implementation.json": (
                output_prefix + "python/implementation.md"
            ),
            source_prefix + "typescript/index.json": (
                output_prefix + "typescript/index.md"
            ),
            source_prefix + "typescript/implementation.json": (
                output_prefix + "typescript/implementation.md"
            ),
        }

        assert actual == expected

    def test__validation__synthetic_parent_first_tree__accepts(
        self,
        *,
        tmp_path: Path,
    ) -> None:
        """Accept substantive named concerns and conditional overlays.

        Parameters
        ----------
        tmp_path
            Disposable root used only for static path and content evidence.
        """
        repository: Path = self._repository(root=tmp_path / "repository")
        self._source(
            repository=repository,
            relative="components/widget/index.json",
            identity="example.architecture.widget",
            text="Shared widget contract.",
        )
        self._source(
            repository=repository,
            relative="components/widget/schematics.json",
            identity="example.architecture.widget.schematics",
            text="Substantive widget schematic.",
        )
        self._source(
            repository=repository,
            relative="components/widget/python/implementation.json",
            identity="example.architecture.widget.python-implementation",
            text="The [parent](../index.md) owns the shared contract.",
        )
        self._output(
            repository=repository,
            relative="components/widget/index.md",
            source="specs/json/architecture/components/widget/index.json",
            body=(
                "[Schematic](schematics.md) and "
                "[Python](python/implementation.md)."
            ),
        )
        self._output(
            repository=repository,
            relative="components/widget/schematics.md",
            source=(
                "specs/json/architecture/components/widget/schematics.json"
            ),
            body="[Parent](index.md).",
        )
        self._output(
            repository=repository,
            relative="components/widget/python/implementation.md",
            source=(
                "specs/json/architecture/components/widget/python/"
                "implementation.json"
            ),
            body="[Parent](../index.md).",
        )

        result: ArchitectureTopologyResult = self._validate(
            repository=repository
        )

        assert result.passed
        assert result.findings == ()
        assert len(result.source_paths) == 3
        assert len(result.generated_output_paths) == 3

    def test__validation__invalid_tree__reports_closed_findings(
        self,
        *,
        tmp_path: Path,
    ) -> None:
        """Reject duplicate authority, obsolete paths, and broken links.

        Parameters
        ----------
        tmp_path
            Disposable root used only for static negative evidence.
        """
        repository: Path = self._repository(root=tmp_path / "repository")
        self._source(
            repository=repository,
            relative="components/widget/index.json",
            identity="example.architecture.duplicate",
            text="Widget parent.",
        )
        self._source(
            repository=repository,
            relative="components/other/index.json",
            identity="example.architecture.duplicate",
            text="Other parent with duplicate authority.",
        )
        self._source(
            repository=repository,
            relative="components/widget/python/implementation.json",
            identity="example.architecture.widget.python-implementation",
            sections=[],
        )
        self._source(
            repository=repository,
            relative="components/widget/overview.json",
            identity="example.architecture.widget.overview",
            text="Unsupported named concern.",
        )
        self._source(
            repository=repository,
            relative="components/orphan/numerics.json",
            identity="example.architecture.orphan.numerics",
            text="Concern without parent authority.",
        )
        self._source(
            repository=repository,
            relative="src/python/legacy/index.json",
            identity="example.architecture.legacy",
            text="Obsolete language-first authority.",
        )
        self._output(
            repository=repository,
            relative="components/widget/index.md",
            source="specs/json/architecture/components/widget/index.json",
            body=(
                "[Broken](missing.md) [Absolute](/tmp/missing.md) "
                "[Escape](../../../../../outside.md)."
            ),
        )
        self._output(
            repository=repository,
            relative="components/other/index.md",
            source="specs/json/architecture/components/other/index.json",
            body="Other.",
        )
        self._output(
            repository=repository,
            relative="components/widget/python/implementation.md",
            source=(
                "specs/json/architecture/components/widget/python/"
                "implementation.json"
            ),
            body="Empty overlay output.",
        )
        self._output(
            repository=repository,
            relative="obsolete/index.md",
            source="specs/json/architecture/obsolete/index.json",
            body="Obsolete generated output.",
        )
        legacy_output = (
            repository / "docs/architecture/src/python/legacy/index.md"
        )
        legacy_output.parent.mkdir(parents=True, exist_ok=True)
        legacy_output.write_text(
            "# Independently edited output\n",
            encoding="utf-8",
        )

        result: ArchitectureTopologyResult = self._validate(
            repository=repository
        )
        codes: set[str] = {finding.code for finding in result.findings}

        assert not result.passed
        assert codes == {
            "absolute-repository-link",
            "broken-repository-link",
            "duplicate-architecture-authority",
            "empty-architecture-document",
            "escaping-repository-link",
            "invalid-architecture-document-name",
            "incorrect-generated-source-header",
            "invalid-language-overlay-path",
            "language-first-source-path",
            "missing-authoritative-source",
            "missing-generated-output",
            "missing-overlay-parent-link",
            "missing-parent-architecture",
        }

    def _repository(self, *, root: Path) -> Path:
        """Create one minimal canonical Bootstrap-like repository.

        Parameters
        ----------
        root
            Disposable repository path.

        Returns
        -------
        Path
            Canonical repository containing source and output roots.
        """
        root.mkdir()
        (root / "AGENTS.md").write_text("# synthetic owner\n", encoding="utf-8")
        (root / "specs/json/architecture").mkdir(parents=True)
        (root / "docs/architecture").mkdir(parents=True)
        return root.resolve(strict=True)

    def _source(
        self,
        *,
        repository: Path,
        relative: str,
        identity: str,
        text: str | None = None,
        sections: list[dict[str, Any]] | None = None,
    ) -> None:
        """Write one synthetic authoritative Architecture document.

        Parameters
        ----------
        repository
            Canonical disposable repository.
        relative
            Source-root-relative JSON path.
        identity
            Architecture identity supplied independently by the test.
        text
            Optional substantive paragraph text.
        sections
            Optional exact section list overriding the paragraph fixture.
        """
        path = repository / "specs/json/architecture" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if sections is None:
            if text is None:
                raise ValueError("synthetic source requires text or sections")
            sections = [
                {
                    "title": "Contract",
                    "blocks": [{"type": "paragraph", "text": text}],
                    "sections": [],
                }
            ]
        document = {
            "$schema": (
                "https://projectkoios.com/specs/json/architecture/"
                "schema/v0/schema.json"
            ),
            "schema_version": 1,
            "architecture_id": identity,
            "architecture_version": "0.1.0",
            "status": "Draft",
            "title": identity,
            "sections": sections,
        }
        path.write_text(
            json.dumps(document, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def _output(
        self,
        *,
        repository: Path,
        relative: str,
        source: str,
        body: str,
    ) -> None:
        """Write one synthetic generated Markdown output.

        Parameters
        ----------
        repository
            Canonical disposable repository.
        relative
            Output-root-relative Markdown path.
        source
            Repository-relative source path named by the generated header.
        body
            Markdown body used for link evidence.
        """
        path = repository / "docs/architecture" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"<!-- Generated from {source}. -->\n\n{body}\n",
            encoding="utf-8",
        )

    def _validate(self, *, repository: Path) -> ArchitectureTopologyResult:
        """Validate one disposable repository with the production boundary.

        Parameters
        ----------
        repository
            Canonical disposable repository.

        Returns
        -------
        ArchitectureTopologyResult
            Complete static topology result.
        """
        return BootstrapArchitectureTopologyValidator().action(
            request=ArchitectureTopologyRequest(repository=repository)
        )
