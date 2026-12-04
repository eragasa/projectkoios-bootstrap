from __future__ import annotations

import unittest

from projectkoios.bootstrap.integrations.git.worktree.porcelain import (
    GitWorktreePorcelain,
    GitWorktreePorcelainError,
)


class TestGitWorktreePorcelain(unittest.TestCase):
    def test__from_bytes__nul_porcelain__parses_worktrees(self) -> None:
        porcelain = GitWorktreePorcelain.from_bytes(
            b"worktree /repo\0HEAD abc\0branch refs/heads/main\0\0"
            b"worktree /linked\0HEAD def\0detached\0\0"
        )

        self.assertEqual(len(porcelain), 2)
        self.assertEqual(porcelain.worktrees[0].path, "/repo")
        self.assertEqual(porcelain.worktrees[0].head, "abc")
        self.assertEqual(
            porcelain.worktrees[0].branch_ref,
            "refs/heads/main",
        )
        self.assertEqual(porcelain.worktrees[1].path, "/linked")
        self.assertEqual(porcelain.worktrees[1].head, "def")
        self.assertTrue(porcelain.worktrees[1].detached)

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
