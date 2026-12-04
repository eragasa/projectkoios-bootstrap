# `projectkoios.bootstrap.integrations.git.worktree.base`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/integrations/git/worktree/base.py`

## Responsibility

`GitWorktree` is the immutable object representation of one worktree reported
by Git. It owns the recognized worktree fields, correlated state invariants,
unknown-field preservation, Git-porcelain projection, and canonical Project
Koios typed-record serialization. It does not invoke Git, resolve paths, inspect
the filesystem, or decide repository policy.

## Project Koios serialization

`GitWorktree` extends
`projectkoios.serialization.records.BaseTypedRecord` from the pinned Project
Koios generic Python foundation. `_mapping()` projects the semantic fields and
preserved additional metadata. `_from_mapping()` requires the exact field
inventory and exact built-in scalar types. The inherited final `to_dict()`,
`from_dict()`, `to_json()`, and `from_json()` methods provide the common typed
mapping and canonical JSON boundaries.

Bootstrap pins Project Koios commit
`ec3328783d6ce02f597b7a2638306148a3786afc`, which is published on
`origin/migration/generic-python-foundation`. Bootstrap does not duplicate the
serialization foundation.

## Porcelain conversion

`from_porcelain_mapping()` recognizes `worktree`, `HEAD`, `branch`, `bare`,
`detached`, `locked`, and `prunable`. Unknown fields remain in an immutable,
sorted `extra_fields` mapping. `to_porcelain_mapping()` reconstructs the Git
field vocabulary as an independent immutable mapping.

A worktree has at most one of bare, detached, or attached-branch state. Lock and
prunable reasons require their corresponding flags. Construction rejects empty
paths, incorrect concrete scalar types, recognized fields hidden inside
`extra_fields`, and conflicting state.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitWorktree.py`
