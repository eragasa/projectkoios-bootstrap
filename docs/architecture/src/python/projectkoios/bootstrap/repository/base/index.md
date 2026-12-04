# `projectkoios.bootstrap.repository.base`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/repository/base.py`

## Responsibility

`Repository` identifies one local Git worktree by its canonical root path. It
contains no remote, branch, task, owner, or mutation permission. Coordination
code adds those policies separately.

## Construction algorithm

Direct construction and both factories enforce the same repository invariant:
the stored root is an absolute, strictly resolved directory containing a `.git`
worktree marker.

`Repository.from_worktree_root()` accepts an absolute path that may still
contain symlinks or non-normalized components, resolves it strictly, and stores
the canonical result. `Repository.from_canonical_worktree_root()` additionally
requires the supplied path to equal that result. Direct `Repository(root=...)`
construction also requires an already canonical path.

The `.git` marker may be a directory or linked-worktree file. `name` is always
the final component of the canonical path.

Repository-session planning, task-context derivation, branch migration,
Python-intake comparison, worktree inventory and preservation, and staged-index
verification construct this identity before Git-specific work. Aggregators that
consume injected or already-produced repository evidence continue to validate
paths without constructing `Repository`; this preserves their ability to
validate deterministic fixtures independently of a live worktree.

## Failures and invariants

`RepositoryError` is raised before a value is returned when any construction
check fails. The object is frozen and uses slots, so its canonical root cannot
be changed after construction. The class does not execute Git or prove that the
marker belongs to a healthy repository; Git-specific integrations perform any
required command-level confirmation. It does not infer whether repository
content is safe to modify.

## Tests

- `python/tests/projectkoios/bootstrap/repository/test__Repository__from_worktree_root__canonical_identity.py`
