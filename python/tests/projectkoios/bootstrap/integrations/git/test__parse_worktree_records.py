from __future__ import annotations

import unittest

from projectkoios.bootstrap.integrations.git.client import (
    GitCommandError,
    parse_worktree_records,
)


class TestParseWorktreeRecords(unittest.TestCase):
    def test__parse_worktree_records__nul_porcelain__parses(self) -> None:
        records = parse_worktree_records(
            b"worktree /repo\0HEAD abc\0branch refs/heads/main\0\0"
            b"worktree /linked\0HEAD def\0detached\0\0"
        )

        self.assertEqual(
            records,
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

    def test__parse_worktree_records__duplicate_metadata__rejects(self) -> None:
        with self.assertRaisesRegex(
            GitCommandError,
            "duplicate worktree metadata field",
        ):
            parse_worktree_records(b"worktree /repo\0worktree /other\0\0")


if __name__ == "__main__":
    unittest.main()
