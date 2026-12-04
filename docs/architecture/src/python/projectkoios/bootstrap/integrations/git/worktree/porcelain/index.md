# `projectkoios.bootstrap.integrations.git.worktree.porcelain`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/integrations/git/worktree/porcelain.py`

## Responsibility

`GitWorktreePorcelain` is the immutable object representation of
NUL-delimited `git worktree list --porcelain -z` output. It owns worktree
record parsing and representation. It does not invoke Git, inspect the
filesystem, or decide repository policy.

## Construction and parsing

`from_bytes()` scans fields in Git output order. A field with a separating
space becomes a text value; a field without one becomes the boolean value
`True`. Empty NUL fields terminate the current record. A final unterminated
record is retained.

Construction requires at least one record. Every supplied record is copied
into an immutable mapping, including records supplied directly rather than
through `from_bytes()`. The object exposes the ordered `records` tuple and is
itself iterable and sized.

## Failures and limits

`GitWorktreePorcelainError` is raised when the payload contains no records or
repeats a field within one record. Field names and values use the operating
system's Git path decoding through `os.fsdecode`; consumers remain responsible
for requiring specific fields and validating their semantics.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitWorktreePorcelain.py`
