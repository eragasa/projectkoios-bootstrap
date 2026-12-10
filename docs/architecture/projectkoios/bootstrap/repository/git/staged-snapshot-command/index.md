<!-- Generated from specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot-command/index.json. -->

# projectkoios.bootstrap.repository.git.staged_snapshot_command

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot-command/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot-command/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot-command/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.repository.git-staged-snapshot-command`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `f62c877bd935968dff5ee9c8f28fdc12dd7bd6fa22a6f1153628638fe7f85fd9`

## Implementation source

`python/src/projectkoios/bootstrap/repository/git/staged_snapshot_command.py`

## Responsibility

`StagedSnapshotCommand` owns Bootstrap's reviewed validation composition. It constructs an ordered `StagedSnapshotVerification` containing shell syntax, Python tests, Ruff lint, Ruff formatting, and Mypy checks, then delegates exact index materialization and execution to `StagedSnapshotVerifier`.

The repository wrapper contains no validation policy. It only selects the configured interpreter and executes this package module.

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
