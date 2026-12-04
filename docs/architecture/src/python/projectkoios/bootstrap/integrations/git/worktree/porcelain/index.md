# `projectkoios.bootstrap.integrations.git.worktree.porcelain`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/integrations/git/worktree/porcelain.py`

## Responsibility

`GitWorktreePorcelain` is the decoder object for NUL-delimited
`git worktree list --porcelain -z` output. It owns record framing and produces
ordered `GitWorktree` objects. It does not invoke Git, inspect the filesystem,
or decide repository policy.

## Construction and parsing

`from_bytes()` scans fields in Git output order. A field with a separating
space becomes a text value; a field without one becomes the boolean value
`True`. Empty NUL fields terminate the current record. A final unterminated
record is retained.

Each parsed record is passed to `GitWorktree.from_porcelain_mapping()`, so
recognized-field validation and serialization remain owned by the worktree
object. Construction requires at least one worktree. The decoder exposes the
ordered `worktrees` tuple and is itself iterable and sized.

## Failures and limits

`GitWorktreePorcelainError` is raised when the payload contains no records,
repeats a field within one record, or cannot construct a valid `GitWorktree`.
Field names and values use the operating system's Git path decoding through
`os.fsdecode`.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitWorktreePorcelain.py`
