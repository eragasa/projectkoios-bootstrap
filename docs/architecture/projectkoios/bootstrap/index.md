<!-- Generated from specs/json/architecture/projectkoios/bootstrap/index.json. -->

# Project Koios Bootstrap package

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/index.json`](../../../../specs/json/architecture/projectkoios/bootstrap/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.package`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `cbf37b29eebee78cabd75703b4173a78e9bf9c3bee03b88bcbc05b85abb2887c`

## Responsibility

`projectkoios.bootstrap` contains bounded repository coordination, Git and worktree inspection, owner-session startup, task-context derivation, and incubating harness candidates. It does not own product workflows or unrelated component implementation.

## Component map

| Component | Responsibility |
| --- | --- |
| `adapters` | Thin typed adapter boundaries, including the canonical mothership Task-family binding. |
| `console` | Python FastAPI authority, mothership-backed task management, collaboration evidence, Pi callback effects, immutable workspace composition, managed lifecycle, React browser presentation, and the framed Pi peer. |
| `coordination.repository` | Repository-session policy, deterministic planning, and live-launch composition. |
| `coordinators` | Typed Project Koios coordinator implementations that compose external integrations. |
| `harness` | Task-context, Python-intake, and offline-artifact candidates. |
| `integrations.git` | Git repository and worktree identity, bounded execution, and external Git parsing. |
| `integrations.herdr.session` | Herdr continuity inspection and explicit tab and pane launch operations. |
| `integrations.workflow` | Bootstrap application composition over Workflow-owned compiler and runtime contracts and explicitly selected owner operations, without duplicating Workflow or owner semantics. |
| `repository.git` | Repository behavior defined specifically by the Git index and object model. |
| `worktree` | Worktree inventory, preservation, and repository-set behavior. |

Detailed component records live beneath this parent hierarchy. Shared contracts remain at their logical parent; Python or TypeScript overlays contain only language-specific implementation mechanics.

## Source and test mapping

- Source: `python/src/projectkoios/bootstrap/` and `typescript/src/projectkoios/`.
- Python tests: `python/tests/projectkoios/bootstrap/`.
- TypeScript tests: `typescript/tests/projectkoios/` and application-owned tests beneath `typescript/apps/`.
- Sanitized fixtures: `python/tests/fixtures/`.
- Package configuration: `python/pyproject.toml` and `typescript/package.json`.

Repository scripts are thin shell wrappers around tested package objects. Exact staged verification discovers every `#!/bin/sh` file under `scripts/` and validates its syntax with `/bin/sh -n`.
