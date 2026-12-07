"""Verify fail-closed Workflow contract command behavior."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from projectkoios.bootstrap.integrations.workflow.contract_command import (
    WorkflowContractVerificationError,
    WorkflowExternalEffectContractVerifier,
)


class TestWorkflowExternalEffectContractVerifier:
    """Own verification of the isolated exact-test execution boundary."""

    def _verifier(
        self, *, root: Path
    ) -> WorkflowExternalEffectContractVerifier:
        """Construct one verifier with disposable path identities."""
        return WorkflowExternalEffectContractVerifier(
            bootstrap_root=root / "bootstrap",
            workflow_root=root / "workflow",
            workflow_python=Path(sys.executable),
        )

    def test__environment__removes_ambient_pytest_and_python_controls(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Prevent collect-only and plugin injection through the environment."""
        monkeypatch.setenv("PYTEST_ADDOPTS", "--collect-only")
        monkeypatch.setenv("PYTEST_PLUGINS", "hostile_plugin")
        monkeypatch.setenv("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "0")
        monkeypatch.setenv("PYTHONPATH", "/tmp/hostile-python-path")
        monkeypatch.setenv("GIT_INDEX_FILE", "/tmp/hostile-index")
        verifier: WorkflowExternalEffectContractVerifier = self._verifier(
            root=tmp_path
        )

        base_environment: dict[str, str] = verifier._base_environment()
        test_environment: dict[str, str] = verifier._test_environment(
            environment=base_environment,
            temporary_root=tmp_path / "isolated",
        )

        assert "PYTEST_ADDOPTS" not in test_environment
        assert "PYTEST_PLUGINS" not in test_environment
        assert test_environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] == "1"
        assert test_environment["PYTHONPATH"] != "/tmp/hostile-python-path"
        assert test_environment["GIT_OPTIONAL_LOCKS"] == "0"
        assert "GIT_INDEX_FILE" not in test_environment
        assert test_environment["PYTHONPYCACHEPREFIX"] == str(
            tmp_path / "isolated/pycache"
        )

    def test__pytest_report__rejects_collect_only_success(
        self,
        tmp_path: Path,
    ) -> None:
        """Reject a zero-test report despite a successful pytest exit."""
        report_path: Path = tmp_path / "collect-only.xml"
        report_path.write_text(
            "<?xml version='1.0' encoding='utf-8'?>"
            "<testsuites><testsuite name='pytest' tests='0' failures='0' "
            "errors='0' skipped='0'/></testsuites>",
            encoding="utf-8",
        )
        verifier: WorkflowExternalEffectContractVerifier = self._verifier(
            root=tmp_path
        )

        with pytest.raises(
            WorkflowContractVerificationError,
            match="did not execute the exact four tests",
        ):
            verifier._require_pytest_report(report_path=report_path)
