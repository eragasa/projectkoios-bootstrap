from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from projectkoios.bootstrap.repository.git.staged_snapshot import (
    StagedSnapshotVerification,
    StagedSnapshotVerificationError,
    StagedSnapshotVerifier,
    VerificationCommand,
)


def _git(repository: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ("git", "-C", str(repository), *arguments),
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    )
    return completed.stdout.strip()


class TestStagedSnapshotVerifier(unittest.TestCase):
    def test__verify__mixed_worktree__uses_only_index(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory).resolve()
            _git(repository, "init", "--quiet")
            tracked = repository / "tracked.txt"
            tracked.write_text("staged\n", encoding="utf-8")
            ignored = repository / "ignored.txt"
            ignored.write_text("force-tracked\n", encoding="utf-8")
            (repository / ".gitignore").write_text(
                "ignored.txt\n", encoding="utf-8"
            )
            _git(repository, "add", "tracked.txt", ".gitignore")
            _git(repository, "add", "--force", "ignored.txt")
            tracked.write_text("unstaged\n", encoding="utf-8")
            (repository / "untracked.txt").write_text(
                "not staged\n",
                encoding="utf-8",
            )
            verification = StagedSnapshotVerification(
                repository_root=repository,
                checks=(
                    VerificationCommand(
                        label="inspect-index",
                        arguments=(
                            sys.executable,
                            "-c",
                            (
                                "import subprocess; "
                                "from pathlib import Path; "
                                "assert Path('tracked.txt').read_text() "
                                "== 'staged\\n'; "
                                "assert not Path('untracked.txt').exists(); "
                                "assert Path('ignored.txt').read_text() "
                                "== 'force-tracked\\n'; "
                                "assert Path('.git').is_dir(); "
                                "assert subprocess.check_output("
                                "('git', 'status', '--porcelain')) == b''"
                            ),
                        ),
                    ),
                ),
            )

            result = StagedSnapshotVerifier().verify(verification)

            self.assertEqual(result.completed_checks, ("inspect-index",))
            self.assertEqual(result.staged_tree, _git(repository, "write-tree"))
            self.assertEqual(tracked.read_text(encoding="utf-8"), "unstaged\n")

    def test__verify__ignores_inherited_git_template_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            repository = root / "repository"
            template = root / "template"
            hooks = template / "hooks"
            marker = root / "hook-ran"
            repository.mkdir()
            hooks.mkdir(parents=True)
            hook = hooks / "prepare-commit-msg"
            hook.write_text(
                f"#!/bin/sh\nprintf ran > {str(marker)!r}\n",
                encoding="utf-8",
            )
            hook.chmod(0o755)
            _git(repository, "init", "--quiet")
            (repository / "tracked.txt").write_text(
                "staged\n", encoding="utf-8"
            )
            _git(repository, "add", "tracked.txt")
            verification = StagedSnapshotVerification(
                repository_root=repository,
                checks=(
                    VerificationCommand(
                        label="noop",
                        arguments=(sys.executable, "-c", "pass"),
                    ),
                ),
            )

            with patch.dict(os.environ, {"GIT_TEMPLATE_DIR": str(template)}):
                StagedSnapshotVerifier().verify(verification)

            self.assertFalse(marker.exists())

    def test__verify__empty_staged_tree__creates_exact_head(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory).resolve()
            _git(repository, "init", "--quiet")
            verification = StagedSnapshotVerification(
                repository_root=repository,
                checks=(
                    VerificationCommand(
                        label="clean-empty-head",
                        arguments=(
                            sys.executable,
                            "-c",
                            (
                                "import subprocess; "
                                "assert subprocess.check_output("
                                "('git', 'status', '--porcelain')) == b''"
                            ),
                        ),
                    ),
                ),
            )

            result = StagedSnapshotVerifier().verify(verification)

            self.assertEqual(result.completed_checks, ("clean-empty-head",))

    def test__verify__failing_command__reports_exit_status(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory).resolve()
            _git(repository, "init", "--quiet")
            (repository / "tracked.txt").write_text(
                "staged\n",
                encoding="utf-8",
            )
            _git(repository, "add", "tracked.txt")
            verification = StagedSnapshotVerification(
                repository_root=repository,
                checks=(
                    VerificationCommand(
                        label="fails",
                        arguments=(
                            sys.executable,
                            "-c",
                            "raise SystemExit(7)",
                        ),
                    ),
                ),
            )

            with self.assertRaisesRegex(
                StagedSnapshotVerificationError,
                "'fails'.*exit status 7",
            ):
                StagedSnapshotVerifier().verify(verification)

    def test__init__nonpositive_git_timeout__rejects(self) -> None:
        with self.assertRaisesRegex(
            StagedSnapshotVerificationError,
            "Git command timeout must be positive",
        ):
            StagedSnapshotVerifier(git_timeout_seconds=0)


if __name__ == "__main__":
    unittest.main()
