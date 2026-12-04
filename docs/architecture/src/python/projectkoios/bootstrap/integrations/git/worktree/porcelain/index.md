# `projectkoios.bootstrap.integrations.git.worktree.porcelain`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/integrations/git/worktree/porcelain.py`

## Responsibility

`GitWorktreePorcelain` decodes NUL-delimited
`git worktree list --porcelain -z` output. It owns record framing and produces
ordered `GitRepositoryWorktree` objects associated with the caller-supplied
`GitRepository`. It does not invoke Git, inspect the filesystem, or decide
repository policy.

## Construction and parsing

`from_bytes()` requires both the raw payload and repository identity. A field
with a separating space becomes text; a field without one becomes `True`.
Empty NUL fields terminate the current record, and a final unterminated record
is retained.

Each record is passed to
`GitRepositoryWorktree.from_porcelain_mapping()`, so recognized-field
validation, repository association, serialization, and unknown-field
preservation remain owned by the worktree object. Construction requires at
least one worktree. The decoder exposes the ordered `worktrees` tuple and is
iterable and sized.

## Failures and limits

`GitWorktreePorcelainError` is raised when the payload contains no records,
repeats a field within one record, or cannot construct a valid associated
worktree. Field names and values use the operating system's Git path decoding
through `os.fsdecode`.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitWorktreePorcelain.py`
