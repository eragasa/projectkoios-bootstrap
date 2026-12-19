"""Validate Bootstrap's parent-first architecture document topology.

The validator inspects authoritative JSON paths, deterministic Markdown
mirrors, document identities, overlay content, and repository-relative links.
It performs no imports from documented implementation modules and changes no
repository state.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import unquote, urlsplit

from projectkoios.base import (
    DataObjectActionizer,
    DataObjectActionRequest,
    DataObjectActionResult,
    DataObjectModel,
)

_ALLOWED_DOCUMENT_NAMES: frozenset[str] = frozenset(
    {
        "index.json",
        "implementation.json",
        "numerics.json",
        "schematics.json",
        "scientifics.json",
    }
)
_LANGUAGE_NAMES: frozenset[str] = frozenset({"python", "typescript"})
_GENERATED_SOURCE: re.Pattern[str] = re.compile(
    r"^<!-- Generated from (?P<source>.+\.json)\. -->$"
)
_MARKDOWN_LINK: re.Pattern[str] = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
_FENCED_CODE: re.Pattern[str] = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE: re.Pattern[str] = re.compile(r"`[^`\n]*`")


class ArchitectureTopologyError(ValueError):
    """Report invalid validation intent or unavailable repository evidence."""


@dataclass(frozen=True, slots=True)
class ArchitectureTopologyRequest(DataObjectActionRequest):
    """Represent one Bootstrap architecture-topology validation.

    Parameters
    ----------
    repository
        Absolute canonical Bootstrap worktree root.
    source_root
        Normalized repository-relative authoritative Architecture root.
    output_root
        Normalized repository-relative generated Markdown root.
    """

    repository: Path
    source_root: str = "specs/json/architecture"
    output_root: str = "docs/architecture"

    def __post_init__(self) -> None:
        """Validate intrinsic request path identities.

        Raises
        ------
        TypeError
            A field does not use its required concrete Python type.
        ArchitectureTopologyError
            A path is relative, unsafe, or non-normalized.
        """
        if not isinstance(self.repository, Path):
            raise TypeError("repository must be a pathlib Path")
        if not self.repository.is_absolute():
            raise ArchitectureTopologyError(
                "repository must be an absolute path"
            )
        if type(self.source_root) is not str:
            raise TypeError("source root must be a built-in string")
        if type(self.output_root) is not str:
            raise TypeError("output root must be a built-in string")
        source: PurePosixPath = self._relative_root(
            value=self.source_root,
            label="source root",
        )
        output: PurePosixPath = self._relative_root(
            value=self.output_root,
            label="output root",
        )
        if source == output:
            raise ArchitectureTopologyError(
                "source root and output root must differ"
            )

    @property
    def source_path(self) -> PurePosixPath:
        """Return the authoritative root as a POSIX path.

        Returns
        -------
        PurePosixPath
            Validated repository-relative Architecture source root.
        """
        return PurePosixPath(self.source_root)

    @property
    def output_path(self) -> PurePosixPath:
        """Return the generated-output root as a POSIX path.

        Returns
        -------
        PurePosixPath
            Validated repository-relative Architecture output root.
        """
        return PurePosixPath(self.output_root)

    def _relative_root(
        self,
        *,
        value: str,
        label: str,
    ) -> PurePosixPath:
        """Validate one normalized repository-relative POSIX root.

        Parameters
        ----------
        value
            Candidate path supplied by the request.
        label
            Human-readable field label used in diagnostics.

        Returns
        -------
        PurePosixPath
            Validated normalized path.

        Raises
        ------
        ArchitectureTopologyError
            The path is empty, absolute, escaping, or non-normalized.
        """
        if not value or "\\" in value:
            raise ArchitectureTopologyError(
                f"{label} must be a nonempty repository-relative POSIX path"
            )
        path: PurePosixPath = PurePosixPath(value)
        if (
            path.is_absolute()
            or path == PurePosixPath(".")
            or ".." in path.parts
            or path.as_posix() != value
        ):
            raise ArchitectureTopologyError(
                f"{label} must be a normalized repository-relative POSIX path"
            )
        return path


@dataclass(frozen=True, slots=True)
class ArchitectureTopologyFinding(DataObjectModel):
    """Represent one deterministic architecture-topology violation.

    Parameters
    ----------
    code
        Stable machine-readable finding kind.
    path
        Repository-relative path containing the violation.
    message
        Bounded human-readable explanation.
    expected_path
        Exact expected source or output path when applicable.
    """

    code: str
    path: str
    message: str
    expected_path: str | None = None

    def __post_init__(self) -> None:
        """Validate bounded finding evidence.

        Raises
        ------
        TypeError
            A field does not use its required concrete type.
        ArchitectureTopologyError
            A required field is empty.
        """
        for label, value in (
            ("finding code", self.code),
            ("finding path", self.path),
            ("finding message", self.message),
        ):
            if type(value) is not str:
                raise TypeError(f"{label} must be a built-in string")
            if not value:
                raise ArchitectureTopologyError(f"{label} must be nonempty")
        if self.expected_path is not None:
            if type(self.expected_path) is not str:
                raise TypeError(
                    "expected path must be a built-in string or null"
                )
            if not self.expected_path:
                raise ArchitectureTopologyError(
                    "expected path must be nonempty when supplied"
                )


@dataclass(frozen=True, slots=True)
class ArchitectureTopologyResult(DataObjectActionResult):
    """Represent one complete static architecture-topology result.

    Parameters
    ----------
    request
        Immutable validation intent.
    source_paths
        Sorted authoritative Architecture source paths.
    generated_output_paths
        Sorted Markdown paths carrying generated-source headers.
    findings
        Ordered topology, authority, mirroring, and link violations.
    """

    request: ArchitectureTopologyRequest
    source_paths: tuple[str, ...]
    generated_output_paths: tuple[str, ...]
    findings: tuple[ArchitectureTopologyFinding, ...]

    def __post_init__(self) -> None:
        """Validate correlated and deterministically ordered result evidence.

        Raises
        ------
        TypeError
            A result field does not use its required concrete type.
        ArchitectureTopologyError
            Ordered path or finding evidence is inconsistent.
        """
        if not isinstance(self.request, ArchitectureTopologyRequest):
            raise TypeError("request must be an ArchitectureTopologyRequest")
        for label, paths in (
            ("source paths", self.source_paths),
            ("generated output paths", self.generated_output_paths),
        ):
            if type(paths) is not tuple or any(
                type(path) is not str or not path for path in paths
            ):
                raise TypeError(
                    f"{label} must be a tuple of nonempty built-in strings"
                )
            if paths != tuple(sorted(set(paths))):
                raise ArchitectureTopologyError(
                    f"{label} must be sorted and unique"
                )
        if type(self.findings) is not tuple or any(
            not isinstance(finding, ArchitectureTopologyFinding)
            for finding in self.findings
        ):
            raise TypeError(
                "findings must be ArchitectureTopologyFinding values"
            )
        ordered: tuple[ArchitectureTopologyFinding, ...] = tuple(
            sorted(
                self.findings,
                key=lambda finding: (
                    finding.path,
                    finding.code,
                    finding.expected_path or "",
                    finding.message,
                ),
            )
        )
        if self.findings != ordered:
            raise ArchitectureTopologyError(
                "findings must use deterministic path and code order"
            )

    @property
    def passed(self) -> bool:
        """Whether the repository satisfies the complete topology contract.

        Returns
        -------
        bool
            ``True`` only when no finding was produced.
        """
        return not self.findings


@dataclass(frozen=True, slots=True)
class BootstrapArchitectureTopologyValidator(
    DataObjectActionizer[
        ArchitectureTopologyRequest, ArchitectureTopologyResult
    ]
):
    """Validate Bootstrap Architecture paths and generated Markdown."""

    def action(
        self,
        *,
        request: ArchitectureTopologyRequest,
    ) -> ArchitectureTopologyResult:
        """Return the complete topology result for one explicit request.

        Parameters
        ----------
        request
            Exact repository and configured source/output roots.

        Returns
        -------
        ArchitectureTopologyResult
            Deterministic inventory and structural findings.
        """
        return self.validate(request=request)

    def validate(
        self,
        *,
        request: ArchitectureTopologyRequest,
    ) -> ArchitectureTopologyResult:
        """Validate authoritative sources, mirrors, identities, and links.

        Parameters
        ----------
        request
            Exact repository and configured source/output roots.

        Returns
        -------
        ArchitectureTopologyResult
            Deterministic source/output inventories and findings.
        """
        if not isinstance(request, ArchitectureTopologyRequest):
            raise TypeError("request must be an ArchitectureTopologyRequest")
        repository: Path = self._repository(path=request.repository)
        source_root: Path = self._contained_root(
            repository=repository,
            relative=request.source_path,
            label="source root",
        )
        output_root: Path = self._contained_root(
            repository=repository,
            relative=request.output_path,
            label="output root",
        )
        source_files: tuple[Path, ...] = self._source_files(root=source_root)
        output_files: tuple[Path, ...] = self._output_files(root=output_root)
        findings: list[ArchitectureTopologyFinding] = []
        identities: dict[str, str] = {}
        source_paths: set[str] = {
            path.relative_to(repository).as_posix() for path in source_files
        }
        expected_outputs: dict[str, str] = {}
        for source in source_files:
            relative: PurePosixPath = PurePosixPath(
                source.relative_to(source_root).as_posix()
            )
            source_text: str = source.relative_to(repository).as_posix()
            expected_output: Path = output_root.joinpath(
                *relative.with_suffix(".md").parts
            )
            expected_text: str = expected_output.relative_to(
                repository
            ).as_posix()
            expected_outputs[source_text] = expected_text
            findings.extend(
                self._source_path_findings(
                    repository=repository,
                    source_root=source_root,
                    source=source,
                    relative=relative,
                    source_paths=frozenset(source_paths),
                )
            )
            document: Mapping[str, Any] | None = self._document(
                source=source,
                path=source_text,
                findings=findings,
            )
            if document is not None:
                findings.extend(
                    self._document_findings(
                        relative=relative,
                        path=source_text,
                        document=document,
                        identities=identities,
                    )
                )
            if not expected_output.is_file():
                findings.append(
                    ArchitectureTopologyFinding(
                        code="missing-generated-output",
                        path=source_text,
                        expected_path=expected_text,
                        message=(
                            "authoritative Architecture source lacks its exact "
                            "mirrored Markdown output"
                        ),
                    )
                )
            elif self._generated_source(output=expected_output) != source_text:
                findings.append(
                    ArchitectureTopologyFinding(
                        code="incorrect-generated-source-header",
                        path=expected_text,
                        expected_path=source_text,
                        message=(
                            "mirrored Markdown does not name its exact "
                            "authoritative Architecture source"
                        ),
                    )
                )
        generated_output_paths: list[str] = []
        for output in output_files:
            output_text: str = output.relative_to(repository).as_posix()
            findings.extend(
                self._link_findings(
                    repository=repository,
                    output=output,
                    path=output_text,
                )
            )
            generated_source: str | None = self._generated_source(output=output)
            if generated_source is None:
                continue
            generated_output_paths.append(output_text)
            expected_output_text: str | None = expected_outputs.get(
                generated_source
            )
            if generated_source not in source_paths:
                findings.append(
                    ArchitectureTopologyFinding(
                        code="missing-authoritative-source",
                        path=output_text,
                        expected_path=generated_source,
                        message=(
                            "generated Markdown header names an unavailable "
                            "authoritative Architecture source"
                        ),
                    )
                )
            elif expected_output_text != output_text:
                findings.append(
                    ArchitectureTopologyFinding(
                        code="incorrect-generated-output-path",
                        path=output_text,
                        expected_path=expected_output_text,
                        message=(
                            "generated Markdown is not at the exact mirrored "
                            "path for its authoritative source"
                        ),
                    )
                )
        return ArchitectureTopologyResult(
            request=request,
            source_paths=tuple(sorted(source_paths)),
            generated_output_paths=tuple(sorted(generated_output_paths)),
            findings=tuple(
                sorted(
                    findings,
                    key=lambda finding: (
                        finding.path,
                        finding.code,
                        finding.expected_path or "",
                        finding.message,
                    ),
                )
            ),
        )

    def _repository(self, *, path: Path) -> Path:
        """Return one canonical Bootstrap repository root.

        Parameters
        ----------
        path
            Absolute path supplied by the request.

        Returns
        -------
        Path
            Canonical repository root.

        Raises
        ------
        ArchitectureTopologyError
            The path is noncanonical or lacks the Bootstrap owner marker.
        """
        try:
            repository: Path = path.resolve(strict=True)
        except OSError as error:
            raise ArchitectureTopologyError(
                "repository root is unavailable"
            ) from error
        if repository != path:
            raise ArchitectureTopologyError(
                f"repository root must be canonical: {repository}"
            )
        if not (repository / "AGENTS.md").is_file():
            raise ArchitectureTopologyError(
                "repository root lacks the Bootstrap AGENTS.md marker"
            )
        return repository

    def _contained_root(
        self,
        *,
        repository: Path,
        relative: PurePosixPath,
        label: str,
    ) -> Path:
        """Return one existing canonical root contained by the repository.

        Parameters
        ----------
        repository
            Canonical Bootstrap repository root.
        relative
            Validated repository-relative POSIX path.
        label
            Human-readable root label.

        Returns
        -------
        Path
            Canonical contained directory.

        Raises
        ------
        ArchitectureTopologyError
            The root is missing, escaping, or reached through a symlink.
        """
        candidate: Path = repository.joinpath(*relative.parts)
        try:
            resolved: Path = candidate.resolve(strict=True)
            resolved.relative_to(repository)
        except (OSError, ValueError) as error:
            raise ArchitectureTopologyError(
                f"{label} is unavailable or escapes the repository"
            ) from error
        if resolved != candidate or not resolved.is_dir():
            raise ArchitectureTopologyError(
                f"{label} must be a canonical contained directory"
            )
        return resolved

    def _source_files(self, *, root: Path) -> tuple[Path, ...]:
        """Return sorted non-schema Architecture JSON source files.

        Parameters
        ----------
        root
            Canonical Architecture source root.

        Returns
        -------
        tuple[Path, ...]
            Sorted authoritative JSON source files.
        """
        return tuple(
            path
            for path in sorted(root.rglob("*.json"))
            if "schema" not in path.relative_to(root).parts
        )

    def _output_files(self, *, root: Path) -> tuple[Path, ...]:
        """Return sorted Architecture Markdown files.

        Parameters
        ----------
        root
            Canonical generated Architecture output root.

        Returns
        -------
        tuple[Path, ...]
            Sorted Markdown files, including maintained non-generated guides.
        """
        return tuple(sorted(root.rglob("*.md")))

    def _source_path_findings(
        self,
        *,
        repository: Path,
        source_root: Path,
        source: Path,
        relative: PurePosixPath,
        source_paths: frozenset[str],
    ) -> tuple[ArchitectureTopologyFinding, ...]:
        """Return path and parent-authority findings for one source.

        Parameters
        ----------
        repository
            Canonical Bootstrap repository root.
        source_root
            Canonical Architecture source root.
        source
            Current source file.
        relative
            Source-root-relative POSIX path.
        source_paths
            Repository-relative authoritative source inventory.

        Returns
        -------
        tuple[ArchitectureTopologyFinding, ...]
            Deterministically ordered path findings.
        """
        path: str = source.relative_to(repository).as_posix()
        findings: list[ArchitectureTopologyFinding] = []
        parts: tuple[str, ...] = relative.parts
        if any(
            parts[index] == "src"
            and index + 1 < len(parts)
            and parts[index + 1] in _LANGUAGE_NAMES
            for index in range(len(parts))
        ):
            findings.append(
                ArchitectureTopologyFinding(
                    code="language-first-source-path",
                    path=path,
                    message=(
                        "Architecture authority must be component-first rather "
                        "than rooted beneath src/python or src/typescript"
                    ),
                )
            )
        if relative.name not in _ALLOWED_DOCUMENT_NAMES:
            findings.append(
                ArchitectureTopologyFinding(
                    code="invalid-architecture-document-name",
                    path=path,
                    message=(
                        "Architecture documents must use an approved parent or "
                        "named-concern filename"
                    ),
                )
            )
        language_positions: tuple[int, ...] = tuple(
            index
            for index, part in enumerate(parts[:-1])
            if part in _LANGUAGE_NAMES
        )
        language_overlay: bool = bool(language_positions)
        if language_overlay and (
            len(language_positions) != 1
            or language_positions[0] != len(parts) - 2
        ):
            findings.append(
                ArchitectureTopologyFinding(
                    code="invalid-language-overlay-path",
                    path=path,
                    message=(
                        "python or typescript may appear only as the final "
                        "directory of a component overlay"
                    ),
                )
            )
        if relative.name != "index.json":
            if language_overlay and language_positions[-1] == len(parts) - 2:
                parent_relative: PurePosixPath = (
                    relative.parent.parent / "index.json"
                )
            else:
                parent_relative = relative.parent / "index.json"
            parent: str = (
                source_root.joinpath(*parent_relative.parts)
                .relative_to(repository)
                .as_posix()
            )
            if parent not in source_paths:
                findings.append(
                    ArchitectureTopologyFinding(
                        code="missing-parent-architecture",
                        path=path,
                        expected_path=parent,
                        message=(
                            "named concern or language overlay lacks its "
                            "component parent authority"
                        ),
                    )
                )
        return tuple(findings)

    def _document(
        self,
        *,
        source: Path,
        path: str,
        findings: list[ArchitectureTopologyFinding],
    ) -> Mapping[str, Any] | None:
        """Load one Architecture JSON object or append a bounded finding.

        Parameters
        ----------
        source
            Authoritative JSON path.
        path
            Repository-relative source identity.
        findings
            Mutable finding accumulator owned by the current validation.

        Returns
        -------
        Mapping[str, Any] | None
            Parsed JSON object, or ``None`` when parsing fails.
        """
        try:
            value: Any = json.loads(source.read_text(encoding="utf-8"))
        except OSError, UnicodeError, json.JSONDecodeError:
            findings.append(
                ArchitectureTopologyFinding(
                    code="invalid-architecture-json",
                    path=path,
                    message="Architecture source is not a readable JSON object",
                )
            )
            return None
        if not isinstance(value, Mapping):
            findings.append(
                ArchitectureTopologyFinding(
                    code="invalid-architecture-json",
                    path=path,
                    message="Architecture source must contain one JSON object",
                )
            )
            return None
        return value

    def _document_findings(
        self,
        *,
        relative: PurePosixPath,
        path: str,
        document: Mapping[str, Any],
        identities: dict[str, str],
    ) -> tuple[ArchitectureTopologyFinding, ...]:
        """Return identity, content, and overlay-parent findings.

        Parameters
        ----------
        relative
            Source-root-relative source path.
        path
            Repository-relative source identity.
        document
            Parsed Architecture object.
        identities
            Previously observed architecture identifiers and their paths.

        Returns
        -------
        tuple[ArchitectureTopologyFinding, ...]
            Findings for duplicate authority and empty overlays.
        """
        findings: list[ArchitectureTopologyFinding] = []
        identity: Any = document.get("architecture_id")
        if type(identity) is not str or not identity:
            findings.append(
                ArchitectureTopologyFinding(
                    code="missing-architecture-identity",
                    path=path,
                    message="Architecture source lacks a nonempty identity",
                )
            )
        elif identity in identities:
            findings.append(
                ArchitectureTopologyFinding(
                    code="duplicate-architecture-authority",
                    path=path,
                    expected_path=identities[identity],
                    message=(
                        "architecture identity is already owned by another "
                        "authoritative source"
                    ),
                )
            )
        else:
            identities[identity] = path
        sections: Any = document.get("sections")
        if not isinstance(sections, list) or not self._has_substance(
            value=sections
        ):
            findings.append(
                ArchitectureTopologyFinding(
                    code="empty-architecture-document",
                    path=path,
                    message=(
                        "Architecture source must contain substantive section "
                        "content"
                    ),
                )
            )
        language_overlay: bool = any(
            part in _LANGUAGE_NAMES for part in relative.parts[:-1]
        )
        if language_overlay and not any(
            "../index.md" in value
            for value in self._string_values(value=document)
        ):
            findings.append(
                ArchitectureTopologyFinding(
                    code="missing-overlay-parent-link",
                    path=path,
                    expected_path="../index.md",
                    message=(
                        "language overlay must link to its parent component "
                        "authority"
                    ),
                )
            )
        return tuple(findings)

    def _has_substance(self, *, value: Any) -> bool:
        """Whether nested section or block data contains substantive content.

        Parameters
        ----------
        value
            JSON-compatible section or block value.

        Returns
        -------
        bool
            ``True`` when content-bearing text, source, or list items exist.
        """
        if isinstance(value, str):
            return bool(value.strip())
        if isinstance(value, list):
            return any(self._has_substance(value=item) for item in value)
        if isinstance(value, Mapping):
            return any(
                key not in {"type", "language", "title"}
                and self._has_substance(value=item)
                for key, item in value.items()
            )
        return False

    def _string_values(self, *, value: Any) -> Iterator[str]:
        """Yield all nested string values from one JSON-compatible value.

        Parameters
        ----------
        value
            JSON-compatible value to traverse.

        Yields
        ------
        str
            Nested string values in source order.
        """
        if isinstance(value, str):
            yield value
        elif isinstance(value, list):
            for item in value:
                yield from self._string_values(value=item)
        elif isinstance(value, Mapping):
            for item in value.values():
                yield from self._string_values(value=item)

    def _generated_source(self, *, output: Path) -> str | None:
        """Return the authoritative path named by a generated Markdown header.

        Parameters
        ----------
        output
            Architecture Markdown path.

        Returns
        -------
        str | None
            Repository-relative authoritative path, or ``None`` for a
            maintained non-generated document.
        """
        try:
            with output.open("r", encoding="utf-8") as stream:
                first_line: str = stream.readline().rstrip("\n")
        except (OSError, UnicodeError) as error:
            raise ArchitectureTopologyError(
                f"Architecture output cannot be read: {output}"
            ) from error
        match: re.Match[str] | None = _GENERATED_SOURCE.fullmatch(first_line)
        return None if match is None else match.group("source")

    def _link_findings(
        self,
        *,
        repository: Path,
        output: Path,
        path: str,
    ) -> tuple[ArchitectureTopologyFinding, ...]:
        """Return broken, absolute, and escaping Markdown-link findings.

        Parameters
        ----------
        repository
            Canonical Bootstrap repository root.
        output
            Markdown document being inspected.
        path
            Repository-relative output identity.

        Returns
        -------
        tuple[ArchitectureTopologyFinding, ...]
            Link-integrity findings in source order.
        """
        try:
            markdown: str = output.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise ArchitectureTopologyError(
                f"Architecture output cannot be read: {output}"
            ) from error
        inspected: str = _INLINE_CODE.sub(
            "",
            _FENCED_CODE.sub("", markdown),
        )
        findings: list[ArchitectureTopologyFinding] = []
        for match in _MARKDOWN_LINK.finditer(inspected):
            target: str = match.group(1).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            elif " " in target:
                target = target.split(" ", 1)[0]
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            relative_target: str = unquote(parsed.path)
            if relative_target.startswith("/"):
                findings.append(
                    ArchitectureTopologyFinding(
                        code="absolute-repository-link",
                        path=path,
                        expected_path=relative_target,
                        message=(
                            "Architecture Markdown links must be repository-"
                            "relative or external URLs"
                        ),
                    )
                )
                continue
            candidate: Path = (output.parent / relative_target).resolve()
            try:
                candidate.relative_to(repository)
            except ValueError:
                findings.append(
                    ArchitectureTopologyFinding(
                        code="escaping-repository-link",
                        path=path,
                        expected_path=relative_target,
                        message=(
                            "Architecture Markdown link escapes the repository"
                        ),
                    )
                )
                continue
            if not candidate.exists():
                findings.append(
                    ArchitectureTopologyFinding(
                        code="broken-repository-link",
                        path=path,
                        expected_path=relative_target,
                        message=(
                            "Architecture Markdown link target does not exist"
                        ),
                    )
                )
        return tuple(findings)


@dataclass(frozen=True, slots=True)
class ArchitectureTopologyCommand:
    """Adapt explicit command arguments to the static topology validator.

    Parameters
    ----------
    validator
        Configured Bootstrap architecture-topology validator.
    """

    validator: BootstrapArchitectureTopologyValidator

    def __post_init__(self) -> None:
        """Validate the injected validator.

        Raises
        ------
        TypeError
            The injected object is not the required validator.
        """
        if not isinstance(
            self.validator,
            BootstrapArchitectureTopologyValidator,
        ):
            raise TypeError(
                "validator must be a BootstrapArchitectureTopologyValidator"
            )

    def action(self, *, argv: Sequence[str] | None = None) -> int:
        """Run argument parsing, validation, and deterministic rendering.

        Parameters
        ----------
        argv
            Explicit arguments excluding the executable name, or ``None`` for
            current process arguments.

        Returns
        -------
        int
            ``0`` for conformance, ``1`` for findings, or ``2`` for invalid
            intent or unavailable repository evidence.
        """
        parser: argparse.ArgumentParser = self._parser()
        options: argparse.Namespace = parser.parse_args(argv)
        try:
            repository: Path = Path(options.repository).resolve(strict=True)
            result: ArchitectureTopologyResult = self.validator.action(
                request=ArchitectureTopologyRequest(
                    repository=repository,
                    source_root=options.source_root,
                    output_root=options.output_root,
                )
            )
        except (ArchitectureTopologyError, OSError) as error:
            print(f"ERROR: {error}", file=sys.stderr)
            return 2
        print(self._render(result=result))
        return 0 if result.passed else 1

    def _parser(self) -> argparse.ArgumentParser:
        """Return the complete command-line parser.

        Returns
        -------
        argparse.ArgumentParser
            Parser for repository and document-root inputs.
        """
        parser = argparse.ArgumentParser(
            prog="verify-architecture-topology",
            description=(
                "Validate Bootstrap parent-first Architecture paths and links"
            ),
        )
        parser.add_argument("--repository", default=".")
        parser.add_argument(
            "--source-root",
            default="specs/json/architecture",
        )
        parser.add_argument(
            "--output-root",
            default="docs/architecture",
        )
        return parser

    def _render(self, *, result: ArchitectureTopologyResult) -> str:
        """Render one deterministic human-readable validation result.

        Parameters
        ----------
        result
            Complete topology validation result.

        Returns
        -------
        str
            Stable Markdown-like command output.
        """
        lines: list[str] = [
            "# Bootstrap architecture topology",
            "",
            f"Outcome: {'passed' if result.passed else 'failed'}",
            f"Architecture sources checked: {len(result.source_paths)}",
            (
                "Generated outputs checked: "
                f"{len(result.generated_output_paths)}"
            ),
        ]
        if result.findings:
            lines.extend(("", "Findings:"))
            for finding in result.findings:
                expected: str = (
                    ""
                    if finding.expected_path is None
                    else f"; expected {finding.expected_path}"
                )
                lines.append(
                    f"- {finding.code}: {finding.path}{expected} — "
                    f"{finding.message}"
                )
        return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the Bootstrap architecture-topology command.

    Parameters
    ----------
    arguments
        Optional command arguments excluding the executable name.

    Returns
    -------
    int
        Command exit status.
    """
    return ArchitectureTopologyCommand(
        validator=BootstrapArchitectureTopologyValidator()
    ).action(argv=arguments)


if __name__ == "__main__":
    raise SystemExit(main())
