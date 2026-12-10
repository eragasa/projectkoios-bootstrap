<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/porcelain/index.json. -->

# projectkoios.bootstrap.integrations.git.worktree.porcelain

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/porcelain/index.json`](../../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/porcelain/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/git/worktree/porcelain/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.git-worktree-porcelain`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `c34d7dc930c1a5b86ab3bd87ea01e706850404108ed674c5a8fb17d5a88a41c3`

## Implementation source

`python/src/projectkoios/bootstrap/integrations/git/worktree/porcelain.py`

## Responsibility

`GitWorktreePorcelain` decodes NUL-delimited `git worktree list --porcelain -z` output. It owns record framing and produces ordered `GitRepositoryWorktree` objects associated with the caller-supplied `GitRepository`. It does not invoke Git, inspect the filesystem, or decide repository policy.

## Construction and parsing

`from_bytes()` requires both the raw payload and repository identity. A field with a separating space becomes text; a field without one becomes `True`. Empty NUL fields terminate the current record, and a final unterminated record is retained.

Each record is passed to `GitRepositoryWorktree.from_porcelain_mapping()`, so recognized-field validation, repository association, serialization, and unknown-field preservation remain owned by the worktree object. Construction requires at least one worktree. The decoder exposes the ordered `worktrees` tuple and is iterable and sized.

## Failures and limits

`GitWorktreePorcelainError` is raised when the payload contains no records, repeats a field within one record, or cannot construct a valid associated worktree. Field names and values use the operating system's Git path decoding through `os.fsdecode`.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitWorktreePorcelain.py`
