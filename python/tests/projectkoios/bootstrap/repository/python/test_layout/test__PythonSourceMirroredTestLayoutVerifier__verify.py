"""Software-verification tests for source-mirrored Python test paths.

These tests exercise only bounded Git path evidence. They do not import the
synthetic calculator source or establish production calculator behavior.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, cast

from projectkoios.bootstrap.integrations.git.client import GitClient
from projectkoios.bootstrap.repository.python.test_layout import (
    PythonSourceMirroredTestLayoutVerifier,
)


class TestPythonSourceMirroredTestLayoutVerifier:
    """Own structural verification of newly introduced Python test paths."""

    def test__verify__accepts_compliant_source_mirrored_fixture(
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
        repository, base_commit = self._repository(tmp_path=tmp_path)
        fixture_root = self._fixture_root(repository_root=repository_root)
        self._materialize(
            repository=repository,
            cases=self._fixture_cases(
                path=fixture_root / "compliant-paths.json"
            ),
        )
        head_commit = self._commit_all(
            repository=repository,
            message="add compliant fixture",
        )

        result = self._verifier().verify(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
            source_root="python/src",
            test_root="python/tests",
        )

        assert result.passed
        assert result.findings == ()
        assert result.checked_test_paths == (
            "python/tests/example/calculators/dft/pw/calculator/"
            "test__PlaneWaveCalculator__execute.py",
            "python/tests/example/calculators/test__init__exports.py",
        )

    def test__verify__reports_representative_noncompliant_paths(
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
        repository, base_commit = self._repository(tmp_path=tmp_path)
        fixture_root = self._fixture_root(repository_root=repository_root)
        compliant_cases = self._fixture_cases(
            path=fixture_root / "compliant-paths.json"
        )
        self._materialize(
            repository=repository,
            cases=[
                case
                for case in compliant_cases
                if cast(str, case["path"]).startswith("python/src/")
            ],
        )
        cases = self._fixture_cases(
            path=fixture_root / "noncompliant-paths.json"
        )
        self._materialize(repository=repository, cases=cases)
        head_commit = self._commit_all(
            repository=repository,
            message="add noncompliant fixtures",
        )

        result = self._verifier().verify(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
            source_root="python/src",
            test_root="python/tests",
        )

        findings_by_path: dict[str, list[dict[str, str | None]]] = {}
        for finding in result.findings:
            findings_by_path.setdefault(finding.path, []).append(
                {
                    "code": finding.code,
                    "expected_path": finding.expected_path,
                }
            )
        assert not result.passed
        assert findings_by_path == {
            cast(str, case["path"]): cast(
                list[dict[str, str | None]],
                case["expected_findings"],
            )
            for case in cases
        }

    def test__verify__does_not_sweep_modified_legacy_paths(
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
        repository, _ = self._repository(tmp_path=tmp_path)
        legacy = (
            repository / "python/tests/example/calculators/"
            "test__PlaneWaveCalculator__execute.py"
        )
        legacy.parent.mkdir(parents=True, exist_ok=True)
        legacy.write_text('"""Legacy placement."""\n', encoding="utf-8")
        base_commit = self._commit_all(
            repository=repository,
            message="add legacy test",
        )
        legacy.write_text(
            '"""Modified legacy placement."""\n',
            encoding="utf-8",
        )
        head_commit = self._commit_all(
            repository=repository,
            message="modify legacy test",
        )

        result = self._verifier().verify(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
            source_root="python/src",
            test_root="python/tests",
        )

        assert result.passed
        assert result.changed_paths == ()
        assert result.checked_test_paths == ()

    def test__verify__makes_single_underscore_module_rule_configurable(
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
        repository, base_commit = self._repository(tmp_path=tmp_path)
        private_module = (
            repository / "python/src/example/calculators/_calculator.py"
        )
        special_file = repository / "python/src/example/calculators/__init__.py"
        private_module.parent.mkdir(parents=True, exist_ok=True)
        private_module.write_text("VALUE = 1\n", encoding="utf-8")
        special_file.write_text("__all__ = []\n", encoding="utf-8")
        head_commit = self._commit_all(
            repository=repository,
            message="add underscore modules",
        )

        default_result = self._verifier().verify(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
            source_root="python/src",
            test_root="python/tests",
        )
        strict_result = self._verifier().verify(
            repository=repository,
            base_ref=base_commit,
            head_ref=head_commit,
            source_root="python/src",
            test_root="python/tests",
            forbid_leading_underscore_modules=True,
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
        """
        return cast(
            list[dict[str, Any]],
            json.loads(path.read_text(encoding="utf-8")),
        )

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
            path = repository / cast(str, case["path"])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                cast(str, case.get("content", '"""Path fixture."""\n')),
                encoding="utf-8",
            )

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
        """
        return repository_root / "python/tests/fixtures/python-test-layout"

    def _verifier(self) -> PythonSourceMirroredTestLayoutVerifier:
        """Return a verifier with bounded read-only Git configuration."""
        return PythonSourceMirroredTestLayoutVerifier(
            git=GitClient(
                disable_optional_locks=True,
                preserve_global_config=False,
            )
        )

    def _repository(self, *, tmp_path: Path) -> tuple[Path, str]:
        """Create an isolated Git repository and return its empty base commit.

        Parameters
        ----------
        tmp_path
            Pytest-managed isolated directory.
        """
        repository = (tmp_path / "repository").resolve()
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
        return repository, self._git(
            repository=repository,
            arguments=("rev-parse", "HEAD"),
        ).strip()

    def _commit_all(self, *, repository: Path, message: str) -> str:
        """Commit all fixture changes and return the exact commit identity.

        Parameters
        ----------
        repository
            Isolated test repository.
        message
            Deterministic local commit message.
        """
        self._git(repository=repository, arguments=("add", "."))
        self._git(
            repository=repository,
            arguments=("commit", "-q", "-m", message),
        )
        return self._git(
            repository=repository,
            arguments=("rev-parse", "HEAD"),
        ).strip()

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
        """
        return subprocess.run(
            ["git", "-C", str(repository), *arguments],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
