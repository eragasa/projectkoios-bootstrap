"""Verify source-mirrored Python test paths without executing owner code.

The module provides immutable request, finding, and result records; one
read-only validator; and a thin command adapter. Validation inspects only Git
path evidence for exact commits and never imports repository Python modules.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from projectkoios.base import (
    DataObjectActionizer,
    DataObjectActionRequest,
    DataObjectActionResult,
    DataObjectModel,
)
from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    decode,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)

_ARTIFACT_NAME: re.Pattern[str] = re.compile(r"[a-z][a-z0-9_]*\Z")
_CLASS_NAME: re.Pattern[str] = re.compile(r"[A-Z][A-Za-z0-9]*\Z")
_METHOD_NAME: re.Pattern[str] = re.compile(r"[a-z][a-z0-9_]*\Z")
_SLUG_NAME: re.Pattern[str] = re.compile(r"[a-z0-9][a-z0-9_]*\Z")
_EVIDENCE_CATEGORIES: frozenset[str] = frozenset(
    {
        "numerical_verification",
        "scientific_validation",
        "software_verification",
        "uncertainty_quantification",
    }
)
_MAX_GIT_OUTPUT_BYTES: int = 10_000_000


class PythonTestLayoutError(ValueError):
    """Report invalid validation intent or unavailable Git path evidence."""


@dataclass(frozen=True, slots=True)
class PythonTestLayoutRequest(DataObjectActionRequest):
    """Represent one exact source-mirrored test-layout validation.

    Parameters
    ----------
    repository
        Absolute Git worktree root, canonicalized by the validator.
    base_ref
        Explicit base revision already available in the repository.
    head_ref
        Explicit head revision already available in the repository.
    source_root
        Normalized repository-relative POSIX source package root.
    test_root
        Normalized repository-relative POSIX test package root.
    forbid_leading_underscore_modules
        Whether added or renamed ordinary single-leading-underscore modules
        are rejected. Double-underscore Python special files remain allowed.
    """

    repository: Path
    base_ref: str
    head_ref: str
    source_root: str
    test_root: str
    forbid_leading_underscore_modules: bool = False

    def __post_init__(self) -> None:
        """Validate intrinsic request identity and path invariants.

        Raises
        ------
        TypeError
            A field does not use its required concrete Python type.
        PythonTestLayoutError
            A path or revision field is empty, unsafe, or contradictory.
        """
        if not isinstance(self.repository, Path):
            raise TypeError("repository must be a pathlib Path")
        if not self.repository.is_absolute():
            raise PythonTestLayoutError("repository must be an absolute path")
        for label, reference in (
            ("base ref", self.base_ref),
            ("head ref", self.head_ref),
        ):
            if type(reference) is not str:
                raise TypeError(f"{label} must be a built-in string")
            if not reference or reference.startswith("-"):
                raise PythonTestLayoutError(
                    f"{label} must be a nonempty Git revision"
                )
        if type(self.source_root) is not str:
            raise TypeError("source root must be a built-in string")
        if type(self.test_root) is not str:
            raise TypeError("test root must be a built-in string")
        if type(self.forbid_leading_underscore_modules) is not bool:
            raise TypeError(
                "forbid_leading_underscore_modules must be a built-in boolean"
            )
        source: PurePosixPath = self._normalized_root(
            value=self.source_root,
            label="source root",
        )
        tests: PurePosixPath = self._normalized_root(
            value=self.test_root,
            label="test root",
        )
        if source == tests:
            raise PythonTestLayoutError(
                "source root and test root must be different"
            )

    @property
    def source_path(self) -> PurePosixPath:
        """Return the validated source root as a POSIX path.

        Returns
        -------
        PurePosixPath
            Repository-relative source package root.
        """
        return PurePosixPath(self.source_root)

    @property
    def test_path(self) -> PurePosixPath:
        """Return the validated test root as a POSIX path.

        Returns
        -------
        PurePosixPath
            Repository-relative test package root.
        """
        return PurePosixPath(self.test_root)

    def _normalized_root(
        self,
        *,
        value: str,
        label: str,
    ) -> PurePosixPath:
        """Validate one repository-relative POSIX root.

        Parameters
        ----------
        value
            Candidate root supplied by the request.
        label
            Human-readable field label used in diagnostics.

        Returns
        -------
        PurePosixPath
            Normalized repository-relative root.

        Raises
        ------
        PythonTestLayoutError
            The supplied root is empty, absolute, or non-normalized.
        """
        if not value or "\\" in value:
            raise PythonTestLayoutError(
                f"{label} must be a nonempty repository-relative POSIX path"
            )
        path: PurePosixPath = PurePosixPath(value)
        if (
            path.is_absolute()
            or path == PurePosixPath(".")
            or ".." in path.parts
            or path.as_posix() != value
        ):
            raise PythonTestLayoutError(
                f"{label} must be a normalized repository-relative POSIX path"
            )
        return path


@dataclass(frozen=True, slots=True)
class PythonTestLayoutFinding(DataObjectModel):
    """Represent one deterministic source-mirrored path violation.

    Parameters
    ----------
    code
        Stable machine-readable finding kind.
    path
        Repository-relative path that violates the selected convention.
    message
        Bounded human-readable explanation.
    expected_path
        Exact mirrored source path when the finding has one.
    """

    code: str
    path: str
    message: str
    expected_path: str | None = None

    def __post_init__(self) -> None:
        """Validate finding fields as nonempty bounded evidence.

        Raises
        ------
        TypeError
            A field does not use its required concrete Python type.
        PythonTestLayoutError
            A required finding field is empty.
        """
        for label, value in (
            ("finding code", self.code),
            ("finding path", self.path),
            ("finding message", self.message),
        ):
            if type(value) is not str:
                raise TypeError(f"{label} must be a built-in string")
            if not value:
                raise PythonTestLayoutError(f"{label} must be nonempty")
        if self.expected_path is not None:
            if type(self.expected_path) is not str:
                raise TypeError(
                    "expected path must be a built-in string or null"
                )
            if not self.expected_path:
                raise PythonTestLayoutError(
                    "expected path must be nonempty when supplied"
                )


@dataclass(frozen=True, slots=True)
class PythonTestLayoutResult(DataObjectActionResult):
    """Represent structural findings for one exact validation request.

    Parameters
    ----------
    request
        Immutable validation intent that produced the result.
    base_commit
        Resolved base commit identity.
    head_commit
        Resolved head commit identity.
    changed_paths
        Added, copied, and renamed-to paths considered by the validator.
    checked_test_paths
        Applicable class-owned, artifact-owned, and package-export test paths.
    findings
        Ordered structural violations.
    """

    request: PythonTestLayoutRequest
    base_commit: str
    head_commit: str
    changed_paths: tuple[str, ...]
    checked_test_paths: tuple[str, ...]
    findings: tuple[PythonTestLayoutFinding, ...]

    def __post_init__(self) -> None:
        """Validate correlated result identities and ordered evidence.

        Raises
        ------
        TypeError
            A result field does not use its required concrete type.
        PythonTestLayoutError
            Commit identities or ordered path relationships are invalid.
        """
        if not isinstance(self.request, PythonTestLayoutRequest):
            raise TypeError("request must be a PythonTestLayoutRequest")
        for label, commit in (
            ("base commit", self.base_commit),
            ("head commit", self.head_commit),
        ):
            if type(commit) is not str:
                raise TypeError(f"{label} must be a built-in string")
            if re.fullmatch(r"[0-9a-f]{40,64}", commit) is None:
                raise PythonTestLayoutError(
                    f"{label} must be a full lowercase object identity"
                )
        for label, paths in (
            ("changed paths", self.changed_paths),
            ("checked test paths", self.checked_test_paths),
        ):
            if type(paths) is not tuple or any(
                type(path) is not str or not path for path in paths
            ):
                raise TypeError(
                    f"{label} must be a tuple of nonempty built-in strings"
                )
            if paths != tuple(sorted(set(paths))):
                raise PythonTestLayoutError(
                    f"{label} must be sorted and unique"
                )
        if not set(self.checked_test_paths).issubset(self.changed_paths):
            raise PythonTestLayoutError(
                "checked test paths must be present in changed paths"
            )
        if type(self.findings) is not tuple or any(
            not isinstance(finding, PythonTestLayoutFinding)
            for finding in self.findings
        ):
            raise TypeError(
                "findings must be a tuple of PythonTestLayoutFinding values"
            )

    @property
    def passed(self) -> bool:
        """Whether every applicable changed path satisfies the convention.

        Returns
        -------
        bool
            ``True`` only when the result contains no structural finding.
        """
        return not self.findings


@dataclass(frozen=True, slots=True)
class PythonTestLayoutValidator(
    DataObjectActionizer[PythonTestLayoutRequest, PythonTestLayoutResult]
):
    """Validate new source-mirrored Python test paths from bounded Git evidence.

    Parameters
    ----------
    git
        Bounded read-only Git integration used to resolve revisions and paths.
    max_git_output_bytes
        Maximum standard-output bytes accepted from each Git inventory command.

    Notes
    -----
    Only added, copied, or renamed-to paths are checked. Modified legacy paths
    are deliberately excluded, and repository Python code is never imported or
    executed.
    """

    git: GitClient
    max_git_output_bytes: int = _MAX_GIT_OUTPUT_BYTES

    def __post_init__(self) -> None:
        """Validate validator dependencies and evidence bounds.

        Raises
        ------
        TypeError
            The Git dependency or output bound has the wrong concrete type.
        PythonTestLayoutError
            The output bound is not positive.
        """
        if not isinstance(self.git, GitClient):
            raise TypeError("git must be a GitClient")
        if type(self.max_git_output_bytes) is not int:
            raise TypeError("max_git_output_bytes must be a built-in integer")
        if self.max_git_output_bytes <= 0:
            raise PythonTestLayoutError("max_git_output_bytes must be positive")

    def action(
        self,
        *,
        request: PythonTestLayoutRequest,
    ) -> PythonTestLayoutResult:
        """Return the structural result for one complete request.

        Parameters
        ----------
        request
            Exact repository, revisions, roots, and optional naming rule.

        Returns
        -------
        PythonTestLayoutResult
            Resolved commit identities and deterministic path findings.
        """
        return self.validate(request=request)

    def validate(
        self,
        *,
        request: PythonTestLayoutRequest,
    ) -> PythonTestLayoutResult:
        """Validate applicable changed paths against source-mirrored placement.

        Parameters
        ----------
        request
            Exact repository, revisions, roots, and optional naming rule.

        Returns
        -------
        PythonTestLayoutResult
            Resolved revisions and deterministic structural findings.
        """
        if not isinstance(request, PythonTestLayoutRequest):
            raise TypeError("request must be a PythonTestLayoutRequest")
        worktree: GitRepositoryWorktree = self._worktree(
            repository=request.repository
        )
        base_commit: str = self._commit(
            repository=worktree.root,
            reference=request.base_ref,
            label="base ref",
        )
        head_commit: str = self._commit(
            repository=worktree.root,
            reference=request.head_ref,
            label="head ref",
        )
        changed_paths: tuple[str, ...] = self._changed_paths(
            repository=worktree.root,
            base_commit=base_commit,
            head_commit=head_commit,
            source_root=request.source_path,
            test_root=request.test_path,
        )
        head_paths: frozenset[str] = self._head_paths(
            repository=worktree.root,
            head_commit=head_commit,
            source_root=request.source_path,
            test_root=request.test_path,
        )
        findings: list[PythonTestLayoutFinding] = []
        checked_tests: list[str] = []
        for changed_path in changed_paths:
            path: PurePosixPath = PurePosixPath(changed_path)
            if path.is_relative_to(request.source_path):
                finding: PythonTestLayoutFinding | None = (
                    self._leading_underscore_finding(
                        path=path,
                        source_root=request.source_path,
                        enabled=request.forbid_leading_underscore_modules,
                    )
                )
                if finding is not None:
                    findings.append(finding)
            if (
                not path.is_relative_to(request.test_path)
                or path.suffix != ".py"
            ):
                continue
            relative_test: PurePosixPath = path.relative_to(request.test_path)
            if not self._is_test_module(path=relative_test):
                continue
            checked_tests.append(path.as_posix())
            findings.extend(
                self._test_path_findings(
                    path=path,
                    relative_test=relative_test,
                    source_root=request.source_path,
                    head_paths=head_paths,
                )
            )
        ordered_findings: tuple[PythonTestLayoutFinding, ...] = tuple(
            sorted(
                findings,
                key=lambda item: (
                    item.path,
                    item.code,
                    item.expected_path or "",
                ),
            )
        )
        return PythonTestLayoutResult(
            request=request,
            base_commit=base_commit,
            head_commit=head_commit,
            changed_paths=changed_paths,
            checked_test_paths=tuple(sorted(checked_tests)),
            findings=ordered_findings,
        )

    def _worktree(self, *, repository: Path) -> GitRepositoryWorktree:
        """Resolve one absolute Git worktree root to its canonical path.

        Parameters
        ----------
        repository
            Absolute candidate Git worktree root.

        Returns
        -------
        GitRepositoryWorktree
            Validated canonical worktree identity.

        Raises
        ------
        PythonTestLayoutError
            The path cannot identify a live Git worktree.
        """
        try:
            worktree: GitRepositoryWorktree = (
                GitRepositoryWorktree.from_worktree_root(repository)
            )
        except GitRepositoryWorktreeError as error:
            raise PythonTestLayoutError(str(error)) from error
        return worktree

    def _commit(
        self,
        *,
        repository: Path,
        reference: str,
        label: str,
    ) -> str:
        """Resolve one explicit revision to a commit identity.

        Parameters
        ----------
        repository
            Canonical Git worktree root.
        reference
            Revision already available in the repository.
        label
            Human-readable request field label.

        Returns
        -------
        str
            Full lowercase commit object identity.

        Raises
        ------
        PythonTestLayoutError
            Git cannot resolve the revision to a full commit identity.
        """
        try:
            result: subprocess.CompletedProcess[bytes] = self.git.run(
                repository,
                "rev-parse",
                "--verify",
                "--end-of-options",
                f"{reference}^{{commit}}",
                max_stdout_bytes=256,
                max_stderr_bytes=4096,
            )
            commit: str = decode(payload=result.stdout, label=label).strip()
        except GitCommandError as error:
            raise PythonTestLayoutError(
                f"{label} could not be resolved to a commit"
            ) from error
        if re.fullmatch(r"[0-9a-f]{40,64}", commit) is None:
            raise PythonTestLayoutError(
                f"{label} did not resolve to a full object identity"
            )
        return commit

    def _changed_paths(
        self,
        *,
        repository: Path,
        base_commit: str,
        head_commit: str,
        source_root: PurePosixPath,
        test_root: PurePosixPath,
    ) -> tuple[str, ...]:
        """Return added, copied, and renamed-to paths in stable order.

        Parameters
        ----------
        repository
            Canonical Git worktree root.
        base_commit
            Exact base commit identity.
        head_commit
            Exact head commit identity.
        source_root
            Validated source package root.
        test_root
            Validated test package root.

        Returns
        -------
        tuple[str, ...]
            Sorted unique paths relevant to the selected roots.

        Raises
        ------
        PythonTestLayoutError
            Bounded Git diff evidence cannot be read or parsed.
        """
        try:
            result: subprocess.CompletedProcess[bytes] = self.git.run(
                repository,
                "diff",
                "--name-status",
                "-z",
                "--find-renames",
                "--find-copies",
                "--diff-filter=ACR",
                base_commit,
                head_commit,
                "--",
                source_root.as_posix(),
                test_root.as_posix(),
                max_stdout_bytes=self.max_git_output_bytes,
                max_stderr_bytes=4096,
            )
            paths: tuple[str, ...] = self._parse_changed_paths(
                payload=result.stdout
            )
        except GitCommandError as error:
            raise PythonTestLayoutError(
                "changed Python paths could not be read"
            ) from error
        return paths

    def _head_paths(
        self,
        *,
        repository: Path,
        head_commit: str,
        source_root: PurePosixPath,
        test_root: PurePosixPath,
    ) -> frozenset[str]:
        """Return source and test paths present at the head commit.

        Parameters
        ----------
        repository
            Canonical Git worktree root.
        head_commit
            Exact head commit identity.
        source_root
            Validated source package root.
        test_root
            Validated test package root.

        Returns
        -------
        frozenset[str]
            Repository-relative source and test paths.

        Raises
        ------
        PythonTestLayoutError
            Bounded Git tree evidence cannot be read or parsed.
        """
        try:
            result: subprocess.CompletedProcess[bytes] = self.git.run(
                repository,
                "ls-tree",
                "-r",
                "-z",
                "--name-only",
                head_commit,
                "--",
                source_root.as_posix(),
                test_root.as_posix(),
                max_stdout_bytes=self.max_git_output_bytes,
                max_stderr_bytes=4096,
            )
            paths: tuple[str, ...] = self._decode_nul_paths(
                payload=result.stdout
            )
        except GitCommandError as error:
            raise PythonTestLayoutError(
                "head Python paths could not be read"
            ) from error
        return frozenset(paths)

    def _parse_changed_paths(self, *, payload: bytes) -> tuple[str, ...]:
        """Parse added and renamed-to paths from NUL-delimited Git evidence.

        Parameters
        ----------
        payload
            Output from ``git diff --name-status -z``.

        Returns
        -------
        tuple[str, ...]
            Sorted unique added, copied, and renamed-to paths.

        Raises
        ------
        PythonTestLayoutError
            The evidence is truncated or contains unsafe paths.
        """
        fields: tuple[str, ...] = self._decode_nul_paths(payload=payload)
        paths: list[str] = []
        index: int = 0
        path: str
        while index < len(fields):
            status: str = fields[index]
            index += 1
            if status.startswith(("C", "R")):
                if index + 1 >= len(fields):
                    raise PythonTestLayoutError(
                        "Git changed-path evidence is truncated"
                    )
                index += 1
                path = fields[index]
                index += 1
            else:
                if index >= len(fields):
                    raise PythonTestLayoutError(
                        "Git changed-path evidence is truncated"
                    )
                path = fields[index]
                index += 1
            self._git_path(value=path)
            paths.append(path)
        return tuple(sorted(set(paths)))

    def _decode_nul_paths(self, *, payload: bytes) -> tuple[str, ...]:
        """Decode one NUL-delimited UTF-8 Git path list.

        Parameters
        ----------
        payload
            Bounded Git standard output.

        Returns
        -------
        tuple[str, ...]
            Decoded fields without the terminal NUL.

        Raises
        ------
        PythonTestLayoutError
            The payload is not terminal-NUL-delimited UTF-8.
        """
        if not payload:
            return ()
        if not payload.endswith(b"\0"):
            raise PythonTestLayoutError(
                "Git path evidence is not NUL terminated"
            )
        try:
            fields: list[str] = (
                payload[:-1]
                .decode(
                    "utf-8",
                    errors="strict",
                )
                .split("\0")
            )
        except UnicodeDecodeError as error:
            raise PythonTestLayoutError(
                "Git path evidence is not UTF-8"
            ) from error
        return tuple(fields)

    def _git_path(self, *, value: str) -> PurePosixPath:
        """Validate one repository-relative Git path.

        Parameters
        ----------
        value
            Decoded path reported by Git.

        Returns
        -------
        PurePosixPath
            Validated repository-relative path.

        Raises
        ------
        PythonTestLayoutError
            Git reported an absolute or non-normalized path.
        """
        path: PurePosixPath = PurePosixPath(value)
        if path.is_absolute() or ".." in path.parts or path.as_posix() != value:
            raise PythonTestLayoutError("Git reported a non-normalized path")
        return path

    def _leading_underscore_finding(
        self,
        *,
        path: PurePosixPath,
        source_root: PurePosixPath,
        enabled: bool,
    ) -> PythonTestLayoutFinding | None:
        """Return the optional ordinary-module naming finding.

        Parameters
        ----------
        path
            Added, copied, or renamed-to source path.
        source_root
            Validated source package root.
        enabled
            Whether the repository selected the optional naming restriction.

        Returns
        -------
        PythonTestLayoutFinding | None
            One finding for a single-leading-underscore ordinary module, or
            ``None`` when the optional rule does not apply.
        """
        if not enabled or path.suffix != ".py":
            return None
        relative: PurePosixPath = path.relative_to(source_root)
        if relative.name.startswith("_") and not relative.name.startswith("__"):
            return PythonTestLayoutFinding(
                code="leading-underscore-module",
                path=path.as_posix(),
                message=(
                    "ordinary module names beginning with one underscore are "
                    "disabled by the selected repository convention"
                ),
            )
        return None

    def _is_test_module(self, *, path: PurePosixPath) -> bool:
        """Whether one changed Python file claims to be a test module.

        Parameters
        ----------
        path
            Test-root-relative candidate path.

        Returns
        -------
        bool
            ``True`` for changed ``test*.py`` modules. Package initializers and
            pytest fixture configuration are excluded.
        """
        name: str = path.name
        return (
            name not in {"__init__.py", "conftest.py"}
            and name.startswith("test")
            and name.endswith(".py")
        )

    def _test_path_findings(
        self,
        *,
        path: PurePosixPath,
        relative_test: PurePosixPath,
        source_root: PurePosixPath,
        head_paths: frozenset[str],
    ) -> tuple[PythonTestLayoutFinding, ...]:
        """Validate one applicable test path against the head tree.

        Parameters
        ----------
        path
            Repository-relative test path.
        relative_test
            Test-root-relative path.
        source_root
            Validated source package root.
        head_paths
            Source and test paths present at the exact head commit.

        Returns
        -------
        tuple[PythonTestLayoutFinding, ...]
            Ordered findings for naming, evidence layering, and mirroring.
        """
        findings: list[PythonTestLayoutFinding] = []
        expected: PurePosixPath
        name: str = relative_test.name
        category: str | None = next(
            (
                part
                for part in relative_test.parts[:-1]
                if part in _EVIDENCE_CATEGORIES
            ),
            None,
        )
        if category is not None:
            findings.append(
                PythonTestLayoutFinding(
                    code="evidence-category-path-layer",
                    path=path.as_posix(),
                    message=(
                        f"{category} is a pytest evidence marker, not a test "
                        "path layer"
                    ),
                )
            )
        if name == "test__init__exports.py":
            expected = source_root / relative_test.parent / "__init__.py"
            expected_text: str = expected.as_posix()
            if expected_text not in head_paths:
                findings.append(
                    PythonTestLayoutFinding(
                        code="missing-mirrored-source",
                        path=path.as_posix(),
                        expected_path=expected_text,
                        message=(
                            "package export test does not mirror an existing "
                            "package initializer at the selected head revision"
                        ),
                    )
                )
            return tuple(findings)
        tokens: list[str] = name.removesuffix(".py").split("__")
        class_owned: bool = (
            len(tokens) >= 2 and bool(tokens[1]) and tokens[1][0].isupper()
        )
        if class_owned:
            valid_class_name: bool = (
                len(tokens) in (3, 4)
                and tokens[0] == "test"
                and _CLASS_NAME.fullmatch(tokens[1]) is not None
                and _METHOD_NAME.fullmatch(tokens[2]) is not None
                and (
                    len(tokens) == 3
                    or _SLUG_NAME.fullmatch(tokens[3]) is not None
                )
            )
            if not valid_class_name:
                findings.append(
                    PythonTestLayoutFinding(
                        code="invalid-class-owned-test-name",
                        path=path.as_posix(),
                        message=(
                            "class-owned tests require "
                            "test__ClassName__methodname.py or "
                            "test__ClassName__methodname__slugname.py"
                        ),
                    )
                )
                return tuple(findings)
            if relative_test.parent == PurePosixPath("."):
                expected = source_root / "<module>.py"
            else:
                module_parent: PurePosixPath = relative_test.parent
                expected = source_root.joinpath(
                    *module_parent.parts[:-1],
                    f"{module_parent.name}.py",
                )
            expected_text = expected.as_posix()
            if expected_text not in head_paths:
                findings.append(
                    PythonTestLayoutFinding(
                        code="missing-mirrored-source",
                        path=path.as_posix(),
                        expected_path=expected_text,
                        message=(
                            "class-owned test path does not mirror an existing "
                            "source module at the selected head revision"
                        ),
                    )
                )
            return tuple(findings)
        artifact_name: str = name.removeprefix("test__").removesuffix(".py")
        valid_artifact_name: bool = (
            name.startswith("test__")
            and "__" not in artifact_name
            and _ARTIFACT_NAME.fullmatch(artifact_name) is not None
        )
        if not valid_artifact_name:
            findings.append(
                PythonTestLayoutFinding(
                    code="invalid-test-module-name",
                    path=path.as_posix(),
                    message=(
                        "tests require a class-owned, artifact-owned, or "
                        "package-export filename"
                    ),
                )
            )
            return tuple(findings)
        expected = source_root / relative_test.parent
        expected_text = f"{expected.as_posix()}/"
        source_package_exists: bool = any(
            source_path.startswith(expected_text) for source_path in head_paths
        )
        if not source_package_exists:
            findings.append(
                PythonTestLayoutFinding(
                    code="missing-mirrored-source-package",
                    path=path.as_posix(),
                    expected_path=expected_text,
                    message=(
                        "artifact-owned test path does not mirror an existing "
                        "source package at the selected head revision"
                    ),
                )
            )
        return tuple(findings)


@dataclass(frozen=True, slots=True)
class PythonTestLayoutCommand:
    """Adapt explicit command arguments to the path-only validator.

    Parameters
    ----------
    validator
        Configured source-mirrored test-layout validator.
    """

    validator: PythonTestLayoutValidator

    def __post_init__(self) -> None:
        """Validate the injected validator.

        Raises
        ------
        TypeError
            The injected object is not the required validator.
        """
        if not isinstance(
            self.validator,
            PythonTestLayoutValidator,
        ):
            raise TypeError("validator must be a PythonTestLayoutValidator")

    def action(self, *, argv: Sequence[str] | None = None) -> int:
        """Run command parsing, validation, and deterministic rendering.

        Parameters
        ----------
        argv
            Explicit arguments excluding the executable name, or ``None`` for
            the current process arguments.

        Returns
        -------
        int
            ``0`` for conformance, ``1`` for findings, or ``2`` for invalid
            inputs and unavailable evidence.
        """
        parser: argparse.ArgumentParser = self._parser()
        options: argparse.Namespace = parser.parse_args(argv)
        try:
            request: PythonTestLayoutRequest = PythonTestLayoutRequest(
                repository=Path(options.repository),
                base_ref=options.base_ref,
                head_ref=options.head_ref,
                source_root=options.source_root,
                test_root=options.test_root,
                forbid_leading_underscore_modules=(
                    options.forbid_leading_underscore_modules
                ),
            )
            result: PythonTestLayoutResult = self.validator.action(
                request=request
            )
        except (PythonTestLayoutError, TypeError, ValueError) as error:
            print(f"error: {error}", file=sys.stderr)
            return 2
        if options.format == "json":
            print(
                json.dumps(
                    self._json_mapping(result=result),
                    indent=2,
                    sort_keys=True,
                )
            )
        else:
            print(self._render_text(result=result), end="")
        return 0 if result.passed else 1

    def _finding_mapping(
        self,
        *,
        finding: PythonTestLayoutFinding,
    ) -> dict[str, str | None]:
        """Project one finding into the command's JSON vocabulary.

        Parameters
        ----------
        finding
            Structural finding produced by the validator.

        Returns
        -------
        dict[str, str | None]
            Stable finding fields for command output.
        """
        return {
            "code": finding.code,
            "expected_path": finding.expected_path,
            "message": finding.message,
            "path": finding.path,
        }

    def _json_mapping(
        self,
        *,
        result: PythonTestLayoutResult,
    ) -> dict[str, Any]:
        """Project one result into deterministic path-only JSON evidence.

        Parameters
        ----------
        result
            Completed structural validation result.

        Returns
        -------
        dict[str, Any]
            Versioned command output without the machine-specific repository
            root.
        """
        findings: list[dict[str, str | None]] = [
            self._finding_mapping(finding=finding)
            for finding in result.findings
        ]
        return {
            "base_commit": result.base_commit,
            "changed_paths": list(result.changed_paths),
            "checked_test_paths": list(result.checked_test_paths),
            "findings": findings,
            "head_commit": result.head_commit,
            "outcome": "passed" if result.passed else "failed",
            "schema": "projectkoios.bootstrap.python-test-layout:1",
            "source_root": result.request.source_root,
            "test_root": result.request.test_root,
        }

    def _parser(self) -> argparse.ArgumentParser:
        """Build the explicit-input command parser.

        Returns
        -------
        argparse.ArgumentParser
            Parser requiring repository, revisions, and package roots.
        """
        parser: argparse.ArgumentParser = argparse.ArgumentParser(
            description=(
                "Verify added, copied, or renamed Python test paths without "
                "importing or executing repository code."
            )
        )
        parser.add_argument("--repository", required=True)
        parser.add_argument("--base-ref", required=True)
        parser.add_argument("--head-ref", required=True)
        parser.add_argument("--source-root", required=True)
        parser.add_argument("--test-root", required=True)
        parser.add_argument(
            "--forbid-leading-underscore-modules",
            action="store_true",
        )
        parser.add_argument(
            "--format",
            choices=("json", "text"),
            default="text",
        )
        return parser

    def _render_text(self, *, result: PythonTestLayoutResult) -> str:
        """Render concise deterministic command output.

        Parameters
        ----------
        result
            Completed structural validation result.

        Returns
        -------
        str
            Human-readable result ending with one newline.
        """
        lines: list[str] = [
            "# Python source-mirrored test layout",
            "",
            f"Outcome: {'passed' if result.passed else 'failed'}",
            f"Base commit: {result.base_commit}",
            f"Head commit: {result.head_commit}",
            f"Changed paths considered: {len(result.changed_paths)}",
            f"Applicable test paths checked: {len(result.checked_test_paths)}",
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
                    f"- {finding.code}: {finding.path}: "
                    f"{finding.message}{expected}"
                )
        return "\n".join(lines) + "\n"


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the source-mirrored test-layout command.

    Parameters
    ----------
    arguments
        Explicit command arguments excluding the executable name, or ``None``
        for current process arguments.

    Returns
    -------
    int
        Command exit status.
    """
    command: PythonTestLayoutCommand = PythonTestLayoutCommand(
        validator=PythonTestLayoutValidator(
            git=GitClient(
                disable_optional_locks=True,
                preserve_global_config=False,
            )
        )
    )
    return command.action(argv=arguments)


if __name__ == "__main__":
    raise SystemExit(main())
