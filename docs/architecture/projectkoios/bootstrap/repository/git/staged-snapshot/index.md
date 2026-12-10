<!-- Generated from specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot/index.json. -->

# projectkoios.bootstrap.repository.git.staged_snapshot

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/repository/git/staged-snapshot/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.repository.git-staged-snapshot`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `774453f14146d45f908ca8dbf2808396a160df6af994cd5863eaad32e364bd12`

## Implementation source

`python/src/projectkoios/bootstrap/repository/git/staged_snapshot.py`

## Responsibility

`StagedSnapshotVerifier` verifies explicit check objects against the exact Git index rather than the caller's mixed working tree. The module owns the repository behavior and uses `integrations.git.client.GitClient` for Git process execution. `VerificationCommand` executes one bounded external command, while `ShellSyntaxVerification` discovers every `#!/bin/sh` file under a bounded snapshot subtree and validates it with `/bin/sh -n`. The verifier does not stage files, modify tracked working-tree content, or include unstaged and untracked files in the verification snapshot.

## Verification algorithm

`verify()`:

1. constructs a `GitRepositoryWorktree` from the supplied absolute canonical worktree root;
2. confirms Git reports that same worktree root;
3. materializes the current index tree identifier with `git write-tree`;
4. checks the index out into a disposable temporary directory;
5. initializes that staged-only content with an explicit empty Git template, force-stages every checked-out index path including force-tracked ignored files, permits an empty initial commit, and requires temporary `HEAD^{tree}` to equal the original staged tree exactly;
6. asks every ordered `SnapshotVerification` object to verify that directory;
7. recomputes the original index tree and rejects concurrent index changes; and
8. runs `git diff --cached --check` before returning evidence.

The result contains the staged tree identifier and the labels of all completed checks. Labels must be unique. Command arguments, environments, bounded search roots, and timeouts are validated before execution.

## Failures, limits, and side effects

`StagedSnapshotVerificationError` covers invalid requests, invalid repository identity, Git failures, command startup failures, timeouts, nonzero command statuses, and index changes during verification. Temporary checkout content is removed when verification exits, including failure paths.

`git write-tree` and `git checkout-index` operate on the existing index and a temporary destination. The verifier creates fresh Git metadata and one local commit only inside that disposable destination. An explicit empty template, sanitation of inherited Git redirection and template variables, disabled global and system configuration, `--no-verify`, and `--no-gpg-sign` prevent inherited hooks, signing, prompting, or repository redirects. The temporary commit is rejected unless its tree identifier exactly equals the original staged tree. Verification commands may produce arbitrary effects of their own; callers are responsible for selecting bounded commands. The verifier does not copy unstaged or untracked repository content into the snapshot.

## Tests

- `python/tests/projectkoios/bootstrap/repository/git/test__StagedSnapshotVerifier.py`
- `python/tests/projectkoios/bootstrap/repository/git/test__StagedSnapshotVerification.py`
- `python/tests/projectkoios/bootstrap/repository/git/test__ShellSyntaxVerification.py`
- `python/tests/projectkoios/bootstrap/repository/git/test__StagedSnapshotCommand.py`
