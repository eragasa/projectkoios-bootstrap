"""Software-verification tests for the source-mirrored layout artifact.

The artifact owner exercises the path convention, command boundary, and bounded
Git evidence. It does not import the synthetic calculator source, execute
calculator behavior, or establish semantic test adequacy beyond the structural
path contract.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, cast

from projectkoios.bootstrap.integrations.git.client import GitClient
from projectkoios.bootstrap.repository.python.test_layout import (
    PythonTestLayoutRequest,
    PythonTestLayoutResult,
    PythonTestLayoutValidator,
)


class TestSourceMirroredTestLayout:
    """Own the repository-level source-mirrored test-layout contract."""

    def test__validation__compliant_paths__accepts(
        self,
        *,
        repository_root: Path,
        tmp_path: Path,
    ) -> None:
        """Accept meaningful class-method and package-export placement.

        Parameters
        ----------
        repository_root
            Active Bootstrap checkout root supplied from pytest configuration.
        tmp_path
            Isolated Git repository used to establish exact base and head
            revisions.

        Notes
        -----
        The synthetic source raises at module import. A pass therefore remains
        path evidence only and cannot depend on calculator execution.
        """
        repository: Path
        base_commit: str
        repository, base_commit = self._repository(tmp_path=tmp_path)
        fixture_root: Path = self._fixture_root(repository_root=repository_root)
        self._materialize(
            repository=repository,
            cases=self._fixture_cases(
                path=fixture_root / "compliant-paths.json"
            ),
        )
        head_commit: str = self._commit_all(
            repository=repository,
            message="add compliant fixture",
        )
        request: PythonTestLayoutRequest = self._request(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
        )

        result: PythonTestLayoutResult = self._validator().validate(
            request=request
        )

        assert result.passed
        assert result.findings == ()
        assert result.checked_test_paths == (
            "python/tests/example/calculators/dft/pw/calculator/"
            "test__PlaneWaveCalculator__execute.py",
            "python/tests/example/calculators/dft/pw/"
            "test__calculator_contract.py",
            "python/tests/example/calculators/test__init__exports.py",
        )

    def test__validation__noncompliant_paths__reports_findings(
        self,
        *,
        repository_root: Path,
        tmp_path: Path,
    ) -> None:
        """Report omitted module leaves, marker layers, and invalid names.

        Parameters
        ----------
        repository_root
            Active Bootstrap checkout root supplied from pytest configuration.
        tmp_path
            Isolated Git repository containing literal noncompliant path
            fixtures and the compliant source files they are compared against.
        """
        repository: Path
        base_commit: str
        repository, base_commit = self._repository(tmp_path=tmp_path)
        fixture_root: Path = self._fixture_root(repository_root=repository_root)
        compliant_cases: list[dict[str, Any]] = self._fixture_cases(
            path=fixture_root / "compliant-paths.json"
        )
        source_cases: list[dict[str, Any]] = [
            case
            for case in compliant_cases
            if cast(str, case["path"]).startswith("python/src/")
        ]
        self._materialize(
            repository=repository,
            cases=source_cases,
        )
        cases: list[dict[str, Any]] = self._fixture_cases(
            path=fixture_root / "noncompliant-paths.json"
        )
        self._materialize(repository=repository, cases=cases)
        head_commit: str = self._commit_all(
            repository=repository,
            message="add noncompliant fixtures",
        )
        request: PythonTestLayoutRequest = self._request(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
        )

        result: PythonTestLayoutResult = self._validator().validate(
            request=request
        )

        findings_by_path: dict[str, list[dict[str, str | None]]] = {}
        for finding in result.findings:
            findings_by_path.setdefault(finding.path, []).append(
                {
                    "code": finding.code,
                    "expected_path": finding.expected_path,
                }
            )
        expected_findings: dict[str, list[dict[str, str | None]]] = {
            cast(str, case["path"]): cast(
                list[dict[str, str | None]],
                case["expected_findings"],
            )
            for case in cases
        }
        assert not result.passed
        assert findings_by_path == expected_findings

    def test__validation__modified_legacy_paths__ignores(
        self,
        *,
        tmp_path: Path,
    ) -> None:
        """Ignore a modified pre-existing path that predates the selected base.

        Parameters
        ----------
        tmp_path
            Isolated Git repository with one legacy test present in the base
            revision and modified in the head revision.
        """
        repository: Path
        ignored_base: str
        repository, ignored_base = self._repository(tmp_path=tmp_path)
        legacy: Path = (
            repository / "python/tests/example/calculators/"
            "test__PlaneWaveCalculator__execute.py"
        )
        legacy.parent.mkdir(parents=True, exist_ok=True)
        legacy.write_text('"""Legacy placement."""\n', encoding="utf-8")
        base_commit: str = self._commit_all(
            repository=repository,
            message="add legacy test",
        )
        legacy.write_text(
            '"""Modified legacy placement."""\n',
            encoding="utf-8",
        )
        head_commit: str = self._commit_all(
            repository=repository,
            message="modify legacy test",
        )
        request: PythonTestLayoutRequest = self._request(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
        )

        result: PythonTestLayoutResult = self._validator().validate(
            request=request
        )

        assert ignored_base != base_commit
        assert result.passed
        assert result.changed_paths == ()
        assert result.checked_test_paths == ()

    def test__module_name_rule__single_underscore__is_configurable(
        self,
        *,
        tmp_path: Path,
    ) -> None:
        """Allow ordinary private modules by default and reject only on opt-in.

        Parameters
        ----------
        tmp_path
            Isolated Git repository containing one ordinary private module and
            one Python special package file.
        """
        repository: Path
        base_commit: str
        repository, base_commit = self._repository(tmp_path=tmp_path)
        private_module: Path = (
            repository / "python/src/example/calculators/_calculator.py"
        )
        special_file: Path = (
            repository / "python/src/example/calculators/__init__.py"
        )
        private_module.parent.mkdir(parents=True, exist_ok=True)
        private_module.write_text("VALUE = 1\n", encoding="utf-8")
        special_file.write_text("__all__ = []\n", encoding="utf-8")
        head_commit: str = self._commit_all(
            repository=repository,
            message="add underscore modules",
        )
        default_request: PythonTestLayoutRequest = self._request(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
        )
        strict_request: PythonTestLayoutRequest = self._request(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
            forbid_leading_underscore_modules=True,
        )

        default_result: PythonTestLayoutResult = self._validator().validate(
            request=default_request
        )
        strict_result: PythonTestLayoutResult = self._validator().validate(
            request=strict_request
        )

        assert default_result.passed
        assert [finding.code for finding in strict_result.findings] == [
            "leading-underscore-module"
        ]
        assert strict_result.findings[0].path.endswith("/_calculator.py")

    def _fixture_cases(
        self,
        *,
        path: Path,
    ) -> list[dict[str, Any]]:
        """Load one maintained path-fixture manifest.

        Parameters
        ----------
        path
            Repository-relative fixture manifest resolved by the caller.

        Returns
        -------
        list[dict[str, Any]]
            Literal path records retained by the fixture manifest.
        """
        cases: list[dict[str, Any]] = cast(
            list[dict[str, Any]],
            json.loads(path.read_text(encoding="utf-8")),
        )
        return cases

    def _materialize(
        self,
        *,
        repository: Path,
        cases: list[dict[str, Any]],
    ) -> None:
        """Write declared path fixtures into an isolated repository.

        Parameters
        ----------
        repository
            Isolated Git repository root.
        cases
            Literal fixture records containing repository-relative paths and
            optional file content.
        """
        for case in cases:
            path: Path = repository / cast(str, case["path"])
            content: str = cast(
                str,
                case.get("content", '"""Path fixture."""\n'),
            )
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

    def _fixture_root(
        self,
        *,
        repository_root: Path,
    ) -> Path:
        """Return the maintained path-only fixture root.

        Parameters
        ----------
        repository_root
            Active Bootstrap checkout root supplied by pytest configuration.

        Returns
        -------
        Path
            Repository-relative fixture directory.
        """
        return repository_root / "python/tests/fixtures/python-test-layout"

    def _request(
        self,
        *,
        repository: Path,
        base_ref: str,
        head_ref: str,
        forbid_leading_underscore_modules: bool = False,
    ) -> PythonTestLayoutRequest:
        """Build one exact verification request for the fixture layout.

        Parameters
        ----------
        repository
            Isolated Git repository root.
        base_ref
            Exact base commit identity.
        head_ref
            Exact head commit identity.
        forbid_leading_underscore_modules
            Whether to enable the separate optional module-name restriction.

        Returns
        -------
        PythonTestLayoutRequest
            Immutable request using the fixture's source and test roots.
        """
        return PythonTestLayoutRequest(
            repository=repository,
            base_ref=base_ref,
            head_ref=head_ref,
            source_root="python/src",
            test_root="python/tests",
            forbid_leading_underscore_modules=(
                forbid_leading_underscore_modules
            ),
        )

    def _validator(self) -> PythonTestLayoutValidator:
        """Return a validator with bounded read-only Git configuration.

        Returns
        -------
        PythonTestLayoutValidator
            Validator configured without ambient Git configuration or locks.
        """
        return PythonTestLayoutValidator(
            git=GitClient(
                disable_optional_locks=True,
                preserve_global_config=False,
            )
        )

    def _repository(self, *, tmp_path: Path) -> tuple[Path, str]:
        """Create an isolated Git repository and its empty base commit.

        Parameters
        ----------
        tmp_path
            Pytest-managed isolated directory.

        Returns
        -------
        tuple[Path, str]
            Canonical repository root and exact empty-base commit identity.
        """
        repository: Path = (tmp_path / "repository").resolve()
        repository.mkdir()
        self._git(repository=repository, arguments=("init", "-q"))
        self._git(
            repository=repository,
            arguments=("config", "user.email", "test@example.invalid"),
        )
        self._git(
            repository=repository,
            arguments=("config", "user.name", "Test User"),
        )
        self._git(
            repository=repository,
            arguments=("commit", "-q", "--allow-empty", "-m", "base"),
        )
        base_commit: str = self._git(
            repository=repository,
            arguments=("rev-parse", "HEAD"),
        ).strip()
        return repository, base_commit

    def _commit_all(self, *, repository: Path, message: str) -> str:
        """Commit all fixture changes and return the exact commit identity.

        Parameters
        ----------
        repository
            Isolated test repository.
        message
            Deterministic local commit message.

        Returns
        -------
        str
            Full commit object identity.
        """
        self._git(repository=repository, arguments=("add", "."))
        self._git(
            repository=repository,
            arguments=("commit", "-q", "-m", message),
        )
        commit: str = self._git(
            repository=repository,
            arguments=("rev-parse", "HEAD"),
        ).strip()
        return commit

    def _git(
        self,
        *,
        repository: Path,
        arguments: tuple[str, ...],
    ) -> str:
        """Run one local Git fixture command.

        Parameters
        ----------
        repository
            Isolated test repository.
        arguments
            Exact Git arguments after ``git -C <repository>``.

        Returns
        -------
        str
            UTF-8 standard output.
        """
        completed: subprocess.CompletedProcess[str] = subprocess.run(
            ["git", "-C", str(repository), *arguments],
            check=True,
            capture_output=True,
            text=True,
        )
        return completed.stdout
