<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/base/index.json. -->

# projectkoios.bootstrap.integrations.git.worktree.base

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/base/index.json`](../../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/base/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/base/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.git-repository-worktree`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `87fce8d6988677ca9c28c21621d17d0a85369842c4ab3c18a6df20739c02db7e`

## Implementation source

`python/src/projectkoios/bootstrap/integrations/git/worktree/base.py`

## Responsibility

`GitRepositoryWorktree` is Bootstrap's Git specialization of `projectkoios.repository.base.RepositoryWorktree`. It composes one `GitRepository` with a local root and owns the Git worktree evidence reported by porcelain: HEAD, attached branch, bare or detached state, lock and prunable state, reasons, and unknown future fields.

The object also extends `projectkoios.serialization.records.BaseTypedRecord`. Its typed mapping includes the logical Git repository identity, common Git directory, worktree root, recognized state, and preserved additional metadata. The inherited final dictionary and canonical-JSON boundaries round-trip the complete association.

## Live-root factories

`from_worktree_root()` accepts an absolute local root, resolves it strictly, requires a `.git` directory or linked-worktree `.git` file, follows an optional `commondir` marker, and constructs the shared `GitRepository` identity. `from_canonical_worktree_root()` additionally requires the supplied root to already equal the strict result. These factories perform filesystem validation; direct construction and porcelain conversion may represent missing or prunable worktree evidence without inspecting the path.

## Porcelain conversion

`from_porcelain_mapping()` requires the associated `GitRepository` and recognizes `worktree`, `HEAD`, `branch`, `bare`, `detached`, `locked`, and `prunable`. Unknown fields remain in an immutable sorted mapping. `to_porcelain_mapping()` reconstructs Git's field vocabulary.

A worktree has at most one of bare, detached, or attached-branch state. Lock and prunable reasons require their flags. Paths must be absolute, scalar types are exact, recognized fields cannot be hidden in `extra_fields`, and conflicting state is rejected.

Bootstrap pins Project Koios commit `48353c3015fa19d3e4f4c3175fd51b318d0f34c7`, published on `origin/migration/generic-python-foundation`.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitRepositoryWorktree.py`
