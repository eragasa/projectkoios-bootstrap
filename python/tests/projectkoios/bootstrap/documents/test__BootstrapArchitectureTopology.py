"""Contracts for Bootstrap component-architecture path mirroring."""

from __future__ import annotations

from pathlib import Path

import pytest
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
    repository_root = (
        configured_root
        if (configured_root / "AGENTS.md").is_file()
        else configured_root.parent
    )
    if not (repository_root / "AGENTS.md").is_file():
        raise ValueError("Pytest root does not identify the Bootstrap checkout")
    return repository_root


class TestBootstrapArchitectureTopology:
    """Own configured parent, concern, and language-overlay path evidence."""

    def test__rendering_context__mirrors_optional_named_leaves(
        self,
        *,
        repository_root: Path,
    ) -> None:
        """Mirror parent and language-specific sources without index-only rules.

        Parameters
        ----------
        repository_root
            Canonical active Bootstrap checkout supplied by the local fixture.

        Notes
        -----
        The expected paths are the reviewed Bootstrap topology contract. The
        configured Project Koios family performs the public path derivation;
        no generated output or implementation constant supplies the oracle.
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
