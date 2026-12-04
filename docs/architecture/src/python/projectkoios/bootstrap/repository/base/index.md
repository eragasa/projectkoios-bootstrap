# `projectkoios.bootstrap.repository.base`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/repository/base.py`

## Responsibility

`Repository` identifies one local Git worktree by its canonical root path. It
contains no remote, branch, task, owner, or mutation permission. Coordination
code adds those policies separately.

## Construction algorithm

`Repository.from_worktree_root()`:

1. requires an absolute input path;
2. resolves the path strictly, including symlinks;
3. requires the result to be a directory; and
4. requires a `.git` worktree marker, which may be a directory or file.

The returned `root` is canonical. `name` is always the final component of that
canonical path.

## Failures and invariants

`RepositoryError` is raised before a value is returned when any construction
check fails. The object is frozen and uses slots, so its canonical root cannot
be changed after construction. The class does not execute Git and does not
infer whether repository content is safe to modify.

## Tests

- `python/tests/projectkoios/bootstrap/repository/test__Repository__from_worktree_root__canonical_identity.py`
