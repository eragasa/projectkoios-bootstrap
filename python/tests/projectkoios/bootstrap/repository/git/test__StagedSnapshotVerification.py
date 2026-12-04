from __future__ import annotations

import unittest
from pathlib import Path

from projectkoios.bootstrap.repository.git.staged_snapshot import (
    StagedSnapshotVerification,
    StagedSnapshotVerificationError,
)


class TestStagedSnapshotVerification(unittest.TestCase):
    def test__init__empty_commands__rejects(self) -> None:
        with self.assertRaisesRegex(
            StagedSnapshotVerificationError,
            "at least one",
        ):
            StagedSnapshotVerification(
                repository_root=Path("/repository"),
                commands=(),
            )


if __name__ == "__main__":
    unittest.main()
