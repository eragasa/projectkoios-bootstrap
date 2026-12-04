# `projectkoios.bootstrap.repository.git.staged_snapshot_command`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/repository/git/staged_snapshot_command.py`

## Responsibility

`StagedSnapshotCommand` owns Bootstrap's reviewed validation composition. It
constructs an ordered `StagedSnapshotVerification` containing shell syntax,
Python tests, Ruff lint, Ruff formatting, and Mypy checks, then delegates exact
index materialization and execution to `StagedSnapshotVerifier`.

The repository wrapper contains no validation policy. It only selects the
configured interpreter and executes this package module.

## Invariants

- Shell syntax validation runs before Python validation.
- The Python executable is explicit and absolute in every Python check.
- The checked repository root is passed unchanged to the staged verifier.
- Expected verification failures emit one bounded error and return status one.
- Successful output identifies the exact staged Git tree.

## Tests

- `python/tests/projectkoios/bootstrap/repository/git/test__StagedSnapshotCommand.py`
- `python/tests/projectkoios/bootstrap/repository/git/test__StagedSnapshotVerifier.py`
- `python/tests/projectkoios/bootstrap/repository/git/test__ShellSyntaxVerification.py`
