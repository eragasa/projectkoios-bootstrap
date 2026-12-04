from __future__ import annotations

import unittest

from projectkoios.bootstrap.integrations.git.worktree.porcelain import (
    GitWorktreePorcelain,
    GitWorktreePorcelainError,
)


class TestGitWorktreePorcelain(unittest.TestCase):
    def test__init__records__copies_immutable_mappings(self) -> None:
        supplied: dict[str, str | bool] = {"worktree": "/repo"}

        porcelain = GitWorktreePorcelain(records=(supplied,))
        supplied["worktree"] = "/changed"

        self.assertEqual(porcelain.records[0]["worktree"], "/repo")

    def test__from_bytes__nul_porcelain__parses_records(self) -> None:
        porcelain = GitWorktreePorcelain.from_bytes(
            b"worktree /repo\0HEAD abc\0branch refs/heads/main\0\0"
            b"worktree /linked\0HEAD def\0detached\0\0"
        )

        self.assertEqual(
            porcelain.records,
            (
                {
                    "worktree": "/repo",
                    "HEAD": "abc",
                    "branch": "refs/heads/main",
                },
                {
                    "worktree": "/linked",
                    "HEAD": "def",
                    "detached": True,
                },
            ),
        )

    def test__from_bytes__empty_payload__rejects(self) -> None:
        with self.assertRaisesRegex(
            GitWorktreePorcelainError,
            "no registered worktrees",
        ):
            GitWorktreePorcelain.from_bytes(b"")

    def test__from_bytes__duplicate_metadata__rejects(self) -> None:
        with self.assertRaisesRegex(
            GitWorktreePorcelainError,
            "duplicate worktree metadata field",
        ):
            GitWorktreePorcelain.from_bytes(
                b"worktree /repo\0worktree /other\0\0"
            )


if __name__ == "__main__":
    unittest.main()
