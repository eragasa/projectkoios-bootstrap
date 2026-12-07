"""Verify the test-only Workflow external-effect adapter contract."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as element_tree
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

_MERGED_REVISION: Final = "46c1796ef6ecc7b186018bcfeb347a6dff981914"
_LOCAL_SOURCE_REVISION: Final = "9eb117dea3595a106e14673306b049bac82a18e5"
_SOURCE_TREE: Final = "9a10fce553c365f1e8e9323f6521afa341f98aa2"
_CONTRACT_TEST: Final = Path(
    "python/contract_tests/workflow/"
    "test__workflow_external_effect_adapter_contract.py"
)
_EXPECTED_TESTS: Final = frozenset(
    {
        "test__adapter__does_not_redispatch_an_uncertain_completed_effect",
        "test__adapter__replay_performs_no_bootstrap_effect",
        "test__adapter__restarts_without_storing_workflow_state",
        "test__contract__pins_exact_source_and_excludes_cancellation",
    }
)


class WorkflowContractVerificationError(RuntimeError):
    """Report a bounded compatibility-verification failure."""


@dataclass(frozen=True, slots=True)
class WorkflowExternalEffectContractVerifier:
    """Verify one exact Workflow source tree with isolated pytest controls.

    Parameters
    ----------
    bootstrap_root
        Canonical Bootstrap repository root containing the contract artifact.
    workflow_root
        Clean Workflow worktree at the exact local source revision.
    workflow_python
        Python executable containing the pinned Workflow test dependencies.
    """

    bootstrap_root: Path
    workflow_root: Path
    workflow_python: Path

    def verify(self) -> None:
        """Run the exact-revision contract and reject incomplete execution.

        Raises
        ------
        WorkflowContractVerificationError
            Source identity, cleanliness, interpreter, test execution, or the
            exact four-test report does not satisfy the closed contract.
        """
        environment: dict[str, str] = self._base_environment()
        self._require_source(environment=environment)
        if not self.workflow_python.is_file() or not os.access(
            self.workflow_python, os.X_OK
        ):
            raise WorkflowContractVerificationError(
                "Workflow verification Python is unavailable"
            )
        contract_test: Path = self.bootstrap_root / _CONTRACT_TEST
        if not contract_test.is_file():
            raise WorkflowContractVerificationError(
                "Bootstrap Workflow contract test is unavailable"
            )
        with tempfile.TemporaryDirectory(
            prefix="projectkoios-bootstrap-workflow-contract-"
        ) as temporary_name:
            temporary_root: Path = Path(temporary_name).resolve(strict=True)
            if temporary_root.is_relative_to(
                self.bootstrap_root
            ) or temporary_root.is_relative_to(self.workflow_root):
                raise WorkflowContractVerificationError(
                    "Workflow contract temporary root must be outside "
                    "repositories"
                )
            test_environment: dict[str, str] = self._test_environment(
                environment=environment,
                temporary_root=temporary_root,
            )
            report_path: Path = temporary_root / "pytest-report.xml"
            result: subprocess.CompletedProcess[bytes] = self._run(
                arguments=(
                    str(self.workflow_python),
                    "-m",
                    "pytest",
                    "-q",
                    "-p",
                    "no:cacheprovider",
                    "-o",
                    "addopts=",
                    f"--junitxml={report_path}",
                    str(contract_test),
                ),
                cwd=self.bootstrap_root,
                environment=test_environment,
                timeout=180.0,
            )
            sys.stdout.buffer.write(result.stdout)
            sys.stderr.buffer.write(result.stderr)
            if result.returncode != 0:
                raise WorkflowContractVerificationError(
                    "Workflow external-effect adapter contract failed"
                )
            self._require_pytest_report(report_path=report_path)
        self._require_source(environment=environment)

    def _base_environment(self) -> dict[str, str]:
        """Return an environment without Git/Python/pytest controls.

        Returns
        -------
        dict[str, str]
            Sanitized environment for read-only Git identity checks.
        """
        environment: dict[str, str] = {
            name: value
            for name, value in os.environ.items()
            if not name.startswith(("GIT_", "PYTEST_", "PYTHON"))
        }
        environment.update(
            {
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_SYSTEM": os.devnull,
                "GIT_OPTIONAL_LOCKS": "0",
                "GIT_TERMINAL_PROMPT": "0",
                "LANG": "C",
                "LC_ALL": "C",
            }
        )
        return environment

    def _test_environment(
        self,
        *,
        environment: dict[str, str],
        temporary_root: Path,
    ) -> dict[str, str]:
        """Return isolated Python and pytest controls for the contract run.

        Parameters
        ----------
        environment
            Sanitized base environment.
        temporary_root
            Disposable root outside both repositories.

        Returns
        -------
        dict[str, str]
            Child environment with exact source and cache locations.
        """
        test_environment: dict[str, str] = dict(environment)
        test_environment.update(
            {
                "PROJECTKOIOS_BOOTSTRAP_CONTRACT_ROOT": str(
                    self.bootstrap_root
                ),
                "PROJECTKOIOS_WORKFLOW_CONTRACT_ROOT": str(self.workflow_root),
                "PROJECTKOIOS_WORKFLOW_MERGED_REVISION": _MERGED_REVISION,
                "PROJECTKOIOS_WORKFLOW_SOURCE_REVISION": (
                    _LOCAL_SOURCE_REVISION
                ),
                "PROJECTKOIOS_WORKFLOW_SOURCE_TREE": _SOURCE_TREE,
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                "PYTHONPYCACHEPREFIX": str(temporary_root / "pycache"),
                "PYTHONPATH": os.pathsep.join(
                    (
                        str(self.workflow_root / "src/python"),
                        str(self.workflow_root / "sdk/src/python"),
                        str(self.bootstrap_root / "python/src"),
                    )
                ),
            }
        )
        return test_environment

    def _run(
        self,
        *,
        arguments: Sequence[str],
        cwd: Path,
        environment: dict[str, str],
        timeout: float,
    ) -> subprocess.CompletedProcess[bytes]:
        """Run one bounded argv-only local verification command.

        Parameters
        ----------
        arguments
            Closed command argument vector.
        cwd
            Existing command working directory.
        environment
            Sanitized child environment.
        timeout
            Positive wall-clock timeout in seconds.

        Returns
        -------
        subprocess.CompletedProcess[bytes]
            Captured command outcome.

        Raises
        ------
        WorkflowContractVerificationError
            Process creation or bounded completion fails.
        """
        try:
            return subprocess.run(
                tuple(arguments),
                cwd=cwd,
                env=environment,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=False,
                timeout=timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise WorkflowContractVerificationError(
                "Workflow contract verification command failed"
            ) from error

    def _require_source(self, *, environment: dict[str, str]) -> None:
        """Require exact Workflow commit, tree, and clean worktree state.

        Parameters
        ----------
        environment
            Sanitized read-only Git environment.

        Raises
        ------
        WorkflowContractVerificationError
            Any exact identity or cleanliness check fails.
        """
        self._require_git_value(
            expression="HEAD^{commit}",
            expected=_LOCAL_SOURCE_REVISION,
            environment=environment,
        )
        self._require_git_value(
            expression="HEAD^{tree}",
            expected=_SOURCE_TREE,
            environment=environment,
        )
        result: subprocess.CompletedProcess[bytes] = self._run(
            arguments=(
                "git",
                "status",
                "--porcelain=v1",
                "-z",
                "--untracked-files=all",
            ),
            cwd=self.workflow_root,
            environment=environment,
            timeout=10.0,
        )
        if result.returncode != 0 or result.stdout:
            raise WorkflowContractVerificationError(
                "Workflow contract source worktree must be clean"
            )

    def _require_git_value(
        self,
        *,
        expression: str,
        expected: str,
        environment: dict[str, str],
    ) -> None:
        """Require one exact read-only Git identity.

        Parameters
        ----------
        expression
            Closed ``git rev-parse`` expression.
        expected
            Required lowercase hexadecimal identity.
        environment
            Sanitized read-only Git environment.

        Raises
        ------
        WorkflowContractVerificationError
            Git fails or reports another identity.
        """
        result: subprocess.CompletedProcess[bytes] = self._run(
            arguments=("git", "rev-parse", "--verify", expression),
            cwd=self.workflow_root,
            environment=environment,
            timeout=10.0,
        )
        try:
            actual: str = result.stdout.decode("utf-8", errors="strict").strip()
        except UnicodeError as error:
            raise WorkflowContractVerificationError(
                "Workflow source identity is not UTF-8"
            ) from error
        if result.returncode != 0 or actual != expected:
            raise WorkflowContractVerificationError(
                "Workflow source identity does not match the pinned contract"
            )

    def _require_pytest_report(self, *, report_path: Path) -> None:
        """Require execution of the exact four owned contract tests.

        Parameters
        ----------
        report_path
            Disposable JUnit XML report emitted by pytest.

        Raises
        ------
        WorkflowContractVerificationError
            The report is absent, malformed, incomplete, skipped, or failing.
        """
        try:
            document: element_tree.ElementTree[element_tree.Element[str]] = (
                element_tree.parse(report_path)
            )
        except (OSError, element_tree.ParseError) as error:
            raise WorkflowContractVerificationError(
                "Workflow contract test report is unavailable"
            ) from error
        cases: list[element_tree.Element[str]] = document.findall(".//testcase")
        names: frozenset[str] = frozenset(
            case.attrib.get("name", "") for case in cases
        )
        owner_suffix: str = "TestWorkflowExternalEffectAdapterContract"
        if (
            len(cases) != len(_EXPECTED_TESTS)
            or names != _EXPECTED_TESTS
            or any(
                not case.attrib.get("classname", "").endswith(owner_suffix)
                for case in cases
            )
            or any(
                case.find(tag) is not None
                for case in cases
                for tag in ("failure", "error", "skipped")
            )
        ):
            raise WorkflowContractVerificationError(
                "Workflow contract did not execute the exact four tests"
            )


def main(argv: Sequence[str] | None = None) -> int:
    """Run exact-revision Workflow compatibility verification.

    Parameters
    ----------
    argv
        Optional command arguments excluding the executable name.

    Returns
    -------
    int
        Zero for exact verified execution; one for a bounded failure.
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description=(
            "verify the Bootstrap fake-effect contract against one exact "
            "Workflow source worktree"
        )
    )
    parser.add_argument(
        "--workflow-root",
        required=True,
        type=Path,
        help="clean Workflow worktree at the pinned local source revision",
    )
    parser.add_argument(
        "--workflow-python",
        type=Path,
        help="Python executable with the pinned Workflow test dependencies",
    )
    arguments: argparse.Namespace = parser.parse_args(argv)
    bootstrap_root: Path = Path(__file__).resolve().parents[6]
    try:
        workflow_root: Path = arguments.workflow_root.resolve(strict=True)
        workflow_python_argument: Path | None = arguments.workflow_python
        workflow_python: Path = (
            workflow_python_argument.absolute()
            if workflow_python_argument is not None
            else workflow_root / ".venv/bin/python"
        )
        verifier: WorkflowExternalEffectContractVerifier = (
            WorkflowExternalEffectContractVerifier(
                bootstrap_root=bootstrap_root,
                workflow_root=workflow_root,
                workflow_python=workflow_python,
            )
        )
        verifier.verify()
    except (OSError, WorkflowContractVerificationError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(
        "Workflow external-effect adapter contract passed for "
        f"merged {_MERGED_REVISION} (local source {_LOCAL_SOURCE_REVISION}, "
        f"tree {_SOURCE_TREE})."
    )
    return 0


__all__ = [
    "WorkflowContractVerificationError",
    "WorkflowExternalEffectContractVerifier",
    "main",
]


if __name__ == "__main__":
    raise SystemExit(main())
