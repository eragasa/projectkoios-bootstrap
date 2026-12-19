"""Verify source-mirrored Python test paths without executing owner code."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    decode,
)
from projectkoios.bootstrap.integrations.git.worktree.base import (
    GitRepositoryWorktree,
    GitRepositoryWorktreeError,
)

_CLASS_NAME = re.compile(r"[A-Z][A-Za-z0-9]*\Z")
_METHOD_NAME = re.compile(r"[a-z][a-z0-9_]*\Z")
_SLUG_NAME = re.compile(r"[a-z0-9][a-z0-9_]*\Z")
_EVIDENCE_CATEGORIES = frozenset(
    {
        "numerical_verification",
        "scientific_validation",
        "software_verification",
        "uncertainty_quantification",
    }
)
_MAX_GIT_OUTPUT_BYTES = 10_000_000


class PythonTestLayoutError(ValueError):
    """Explicit verification inputs or Git evidence are invalid."""


@dataclass(frozen=True, slots=True)
class PythonTestLayoutFinding:
    """One deterministic source-mirrored path violation."""

    code: str
    path: str
    message: str
    expected_path: str | None = None

    def as_dict(self) -> dict[str, str | None]:
        """Return a stable JSON-compatible finding mapping."""
        return {
            "code": self.code,
            "expected_path": self.expected_path,
            "message": self.message,
            "path": self.path,
        }


@dataclass(frozen=True, slots=True)
class PythonTestLayoutResult:
    """Resolved revisions, checked paths, and structural findings."""

    base_commit: str
    head_commit: str
    changed_paths: tuple[str, ...]
    checked_test_paths: tuple[str, ...]
    findings: tuple[PythonTestLayoutFinding, ...]

    @property
    def passed(self) -> bool:
        """Whether every applicable changed path satisfies the convention."""
        return not self.findings

    def as_dict(self) -> dict[str, Any]:
        """Return deterministic JSON-compatible verification evidence."""
        return {
            "base_commit": self.base_commit,
            "changed_paths": list(self.changed_paths),
            "checked_test_paths": list(self.checked_test_paths),
            "findings": [finding.as_dict() for finding in self.findings],
            "head_commit": self.head_commit,
            "outcome": "passed" if self.passed else "failed",
            "schema": "projectkoios.bootstrap.python-test-layout:1",
        }


@dataclass(frozen=True, slots=True)
class PythonSourceMirroredTestLayoutVerifier:
    """Inspect added, copied, or renamed Python paths in two Git revisions.

    Parameters
    ----------
    git
        Bounded read-only Git integration used to resolve revisions and paths.
    max_git_output_bytes
        Maximum standard-output bytes accepted from each Git inventory command.
    """

    git: GitClient
    max_git_output_bytes: int = _MAX_GIT_OUTPUT_BYTES

    def __post_init__(self) -> None:
        """Reject a nonpositive Git evidence bound."""
        if self.max_git_output_bytes <= 0:
            raise PythonTestLayoutError("max_git_output_bytes must be positive")

    def verify(
        self,
        *,
        repository: Path,
        base_ref: str,
        head_ref: str,
        source_root: str,
        test_root: str,
        forbid_leading_underscore_modules: bool = False,
    ) -> PythonTestLayoutResult:
        """Verify applicable changed paths against source-mirrored placement.

        Parameters
        ----------
        repository
            Absolute Git worktree root, canonicalized before Git inspection.
        base_ref
            Explicit base revision already available in the repository.
        head_ref
            Explicit head revision already available in the repository.
        source_root
            Repository-relative POSIX source package root, such as
            ``python/src`` or ``src/python``.
        test_root
            Repository-relative POSIX test package root, such as
            ``python/tests`` or ``tests``.
        forbid_leading_underscore_modules
            Whether added or renamed ordinary modules beginning with one
            underscore are rejected. Double-underscore Python special files
            remain allowed.

        Returns
        -------
        PythonTestLayoutResult
            Exact resolved revisions and deterministic structural findings.

        Notes
        -----
        Only added, copied, or renamed-to paths are checked. Modified legacy
        paths are deliberately excluded, and no repository Python code is
        imported or executed.
        """
        worktree = self._worktree(repository=repository)
        source = _relative_root(value=source_root, label="source root")
        tests = _relative_root(value=test_root, label="test root")
        if source == tests:
            raise PythonTestLayoutError(
                "source root and test root must be different"
            )
        base_commit = self._commit(
            repository=worktree.root,
            reference=base_ref,
            label="base ref",
        )
        head_commit = self._commit(
            repository=worktree.root,
            reference=head_ref,
            label="head ref",
        )
        changed_paths = self._changed_paths(
            repository=worktree.root,
            base_commit=base_commit,
            head_commit=head_commit,
            source_root=source,
            test_root=tests,
        )
        head_paths = self._head_paths(
            repository=worktree.root,
            head_commit=head_commit,
            source_root=source,
            test_root=tests,
        )
        findings: list[PythonTestLayoutFinding] = []
        checked_tests: list[str] = []
        for changed_path in changed_paths:
            path = PurePosixPath(changed_path)
            if path.is_relative_to(source):
                finding = _leading_underscore_finding(
                    path=path,
                    source_root=source,
                    enabled=forbid_leading_underscore_modules,
                )
                if finding is not None:
                    findings.append(finding)
            if not path.is_relative_to(tests) or path.suffix != ".py":
                continue
            relative_test = path.relative_to(tests)
            if not _is_applicable_test_module(relative_test):
                continue
            checked_tests.append(path.as_posix())
            findings.extend(
                _test_path_findings(
                    path=path,
                    relative_test=relative_test,
                    source_root=source,
                    head_paths=head_paths,
                )
            )
        return PythonTestLayoutResult(
            base_commit=base_commit,
            head_commit=head_commit,
            changed_paths=changed_paths,
            checked_test_paths=tuple(sorted(checked_tests)),
            findings=tuple(
                sorted(
                    findings,
                    key=lambda item: (
                        item.path,
                        item.code,
                        item.expected_path or "",
                    ),
                )
            ),
        )

    def _worktree(self, *, repository: Path) -> GitRepositoryWorktree:
        """Resolve one absolute Git worktree root to its canonical path."""
        if not repository.is_absolute():
            raise PythonTestLayoutError("repository must be an absolute path")
        try:
            return GitRepositoryWorktree.from_worktree_root(repository)
        except GitRepositoryWorktreeError as error:
            raise PythonTestLayoutError(str(error)) from error

    def _commit(
        self,
        *,
        repository: Path,
        reference: str,
        label: str,
    ) -> str:
        """Resolve one explicit revision to a commit identity."""
        if not reference or reference.startswith("-"):
            raise PythonTestLayoutError(
                f"{label} must be a nonempty Git revision"
            )
        try:
            result = self.git.run(
                repository,
                "rev-parse",
                "--verify",
                "--end-of-options",
                f"{reference}^{{commit}}",
                max_stdout_bytes=256,
                max_stderr_bytes=4096,
            )
            commit = decode(result.stdout, label).strip()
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
        """Return added, copied, and renamed-to paths in deterministic order."""
        try:
            result = self.git.run(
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
            return _parse_changed_paths(result.stdout)
        except GitCommandError as error:
            raise PythonTestLayoutError(
                "changed Python paths could not be read"
            ) from error

    def _head_paths(
        self,
        *,
        repository: Path,
        head_commit: str,
        source_root: PurePosixPath,
        test_root: PurePosixPath,
    ) -> frozenset[str]:
        """Return source and test paths present at the resolved head commit."""
        try:
            result = self.git.run(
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
            return frozenset(_decode_nul_paths(result.stdout))
        except GitCommandError as error:
            raise PythonTestLayoutError(
                "head Python paths could not be read"
            ) from error


def _relative_root(*, value: str, label: str) -> PurePosixPath:
    """Validate one explicit repository-relative POSIX root."""
    if not value or "\\" in value:
        raise PythonTestLayoutError(
            f"{label} must be a nonempty repository-relative POSIX path"
        )
    path = PurePosixPath(value)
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


def _parse_changed_paths(payload: bytes) -> tuple[str, ...]:
    """Parse ``git diff --name-status -z`` added and renamed-to paths."""
    fields = _decode_nul_paths(payload)
    paths: list[str] = []
    index = 0
    while index < len(fields):
        status = fields[index]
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
        _git_path(path)
        paths.append(path)
    return tuple(sorted(set(paths)))


def _decode_nul_paths(payload: bytes) -> tuple[str, ...]:
    """Decode a NUL-delimited UTF-8 Git path list."""
    if not payload:
        return ()
    if not payload.endswith(b"\0"):
        raise PythonTestLayoutError("Git path evidence is not NUL terminated")
    try:
        fields = payload[:-1].decode("utf-8", errors="strict").split("\0")
    except UnicodeDecodeError as error:
        raise PythonTestLayoutError("Git path evidence is not UTF-8") from error
    return tuple(fields)


def _git_path(value: str) -> PurePosixPath:
    """Validate one repository-relative Git path."""
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value:
        raise PythonTestLayoutError("Git reported a non-normalized path")
    return path


def _leading_underscore_finding(
    *,
    path: PurePosixPath,
    source_root: PurePosixPath,
    enabled: bool,
) -> PythonTestLayoutFinding | None:
    """Return the optional ordinary-module leading-underscore finding."""
    if not enabled or path.suffix != ".py":
        return None
    relative = path.relative_to(source_root)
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


def _is_applicable_test_module(path: PurePosixPath) -> bool:
    """Whether a test filename belongs to this structural convention."""
    name = path.name
    if name == "test__init__exports.py":
        return True
    if not name.startswith("test__") or not name.endswith(".py"):
        return False
    tokens = name.removesuffix(".py").split("__")
    return len(tokens) >= 2 and bool(tokens[1]) and tokens[1][0].isupper()


def _test_path_findings(
    *,
    path: PurePosixPath,
    relative_test: PurePosixPath,
    source_root: PurePosixPath,
    head_paths: frozenset[str],
) -> tuple[PythonTestLayoutFinding, ...]:
    """Validate one applicable class-owned or package-export test path."""
    findings: list[PythonTestLayoutFinding] = []
    category = next(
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
    if relative_test.name == "test__init__exports.py":
        expected = source_root / relative_test.parent / "__init__.py"
    else:
        tokens = relative_test.name.removesuffix(".py").split("__")
        valid_name = (
            len(tokens) in (3, 4)
            and tokens[0] == "test"
            and _CLASS_NAME.fullmatch(tokens[1]) is not None
            and _METHOD_NAME.fullmatch(tokens[2]) is not None
            and (
                len(tokens) == 3 or _SLUG_NAME.fullmatch(tokens[3]) is not None
            )
        )
        if not valid_name:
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
            module_parent = relative_test.parent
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
                    "test path does not mirror an existing source module or "
                    "package initializer at the selected head revision"
                ),
            )
        )
    return tuple(findings)


def _render_text(result: PythonTestLayoutResult) -> str:
    """Render concise deterministic command output."""
    lines = [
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
            expected = (
                ""
                if finding.expected_path is None
                else f"; expected {finding.expected_path}"
            )
            lines.append(
                f"- {finding.code}: {finding.path}: {finding.message}{expected}"
            )
    return "\n".join(lines) + "\n"


def _parser() -> argparse.ArgumentParser:
    """Build the explicit-input command parser."""
    parser = argparse.ArgumentParser(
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


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the source-mirrored test-layout verification command."""
    options = _parser().parse_args(arguments)
    repository = Path(options.repository)
    verifier = PythonSourceMirroredTestLayoutVerifier(
        git=GitClient(
            disable_optional_locks=True,
            preserve_global_config=False,
        )
    )
    try:
        result = verifier.verify(
            repository=repository,
            base_ref=options.base_ref,
            head_ref=options.head_ref,
            source_root=options.source_root,
            test_root=options.test_root,
            forbid_leading_underscore_modules=(
                options.forbid_leading_underscore_modules
            ),
        )
    except (PythonTestLayoutError, TypeError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if options.format == "json":
        print(json.dumps(result.as_dict(), indent=2, sort_keys=True))
    else:
        print(_render_text(result), end="")
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
