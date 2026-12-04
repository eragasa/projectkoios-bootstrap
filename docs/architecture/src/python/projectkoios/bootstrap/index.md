# Python package `projectkoios.bootstrap`

**Status:** Current

## Responsibility

`projectkoios.bootstrap` contains bounded repository coordination, Git and
worktree inspection, owner-session startup, task-context derivation, and
incubating harness candidates. It does not own product workflows or component
implementation.

## Package map

| Package | Responsibility | Detailed documentation |
| --- | --- | --- |
| `adapters` | Thin typed adapter boundaries. | [Adapter architecture](../../../../adapters.md) |
| `branch` | Default-branch records and explicit migration behavior. | Candidate and task records under `docs/`. |
| `coordination.repository` | Repository-session policy, deterministic planning, and live-launch composition. | [Named repository sessions](../../../../../candidates/named-repository-sessions.md) |
| `harness` | Coordinator startup, task-context, Python-intake, and offline-artifact candidates. | Corresponding pages under `docs/candidates/`. |
| `integrations.git` | Bounded execution and parsing at the external Git application boundary. | [`integrations.git.client`](integrations/git/client/) |
| `integrations.herdr.session` | Herdr continuity inspection and explicit tab/pane launch operations. | [Adapter architecture](../../../../adapters.md) |
| `repository` | Canonical local repository identity, preservation, and worktree summary projections. | Corresponding pages under `docs/candidates/`. |
| `repository.git` | Repository behavior defined specifically by the Git index and object model. | [`repository.git.staged_snapshot`](repository/git/staged_snapshot/) |
| `worktree` | Worktree inventory, preservation, and repository-set behavior. | [Adapter architecture](../../../../adapters.md) |

Detailed source pages:

- [`coordination.repository.session`](coordination/repository/session/)
- [`integrations.git.client`](integrations/git/client/)
- [`integrations.git.worktree.base`](integrations/git/worktree/base/)
- [`integrations.git.worktree.porcelain`](integrations/git/worktree/porcelain/)
- [`integrations.herdr.session.launch`](integrations/herdr/session/launch/)
- [`repository.base`](repository/base/)
- [`repository.git.staged_snapshot`](repository/git/staged_snapshot/)

## Source and test mapping

- Source: `python/src/projectkoios/bootstrap/`
- Mirrored package tests: `python/tests/projectkoios/bootstrap/`
- Repository-script tests: `python/tests/scripts/`
- Sanitized fixtures: `python/tests/fixtures/`
- Package configuration: `python/pyproject.toml`

The package is discovered from the canonical Python `src` layout. Repository
scripts are thin shell wrappers: they select the configured interpreter, add
`python/src` to `PYTHONPATH`, and invoke behavior owned by package objects.

## Configuration

See the [configuration guide](../../../../../userguide/configuration/) for the
Python package, Pytest, Ruff, and Mypy boundaries.
