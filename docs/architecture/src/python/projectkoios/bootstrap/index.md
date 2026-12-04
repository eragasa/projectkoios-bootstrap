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
| `coordinators` | Typed Project Koios coordinator implementations that compose external integrations. | [`HerdrCoordinator`](HerdrCoordinator/) |
| `harness` | Task-context, Python-intake, and offline-artifact candidates. | Corresponding pages under `docs/candidates/`. |
| `integrations.git` | Bounded execution and parsing at the external Git application boundary. | [`integrations.git.client`](integrations/git/client/) |
| `integrations.herdr.session` | Herdr continuity inspection and explicit tab/pane launch operations. | [Adapter architecture](../../../../adapters.md) |
| `repository` | Canonical local repository identity, preservation, and worktree summary projections. | Corresponding pages under `docs/candidates/`. |
| `repository.git` | Repository behavior defined specifically by the Git index and object model. | [`repository.git.staged_snapshot`](repository/git/staged_snapshot/) |
| `worktree` | Worktree inventory, preservation, and repository-set behavior. | [Adapter architecture](../../../../adapters.md) |

Detailed source pages:

- [`coordination.repository.session`](coordination/repository/session/)
- [`HerdrCoordinator`](HerdrCoordinator/)
- [`HerdrCoordinatorPlan`](HerdrCoordinatorPlan/)
- [`HerdrIntegration`](HerdrIntegration/)
- [`integrations.git.client`](integrations/git/client/)
- [`integrations.git.worktree.base`](integrations/git/worktree/base/)
- [`integrations.git.worktree.porcelain`](integrations/git/worktree/porcelain/)
- [`integrations.herdr.session.launch`](integrations/herdr/session/launch/)
- [`repository.base`](repository/base/)
- [`repository.git.staged_snapshot`](repository/git/staged_snapshot/)
- [`repository.git.staged_snapshot_command`](repository/git/staged_snapshot_command/)

## Source and test mapping

- Source: `python/src/projectkoios/bootstrap/`
- Mirrored package-object tests: `python/tests/projectkoios/bootstrap/`
- Sanitized fixtures: `python/tests/fixtures/`
- Package configuration: `python/pyproject.toml`

The package is discovered from the canonical Python `src` layout. Repository
scripts are thin shell wrappers around `scripts/lib/run-python-module`. The
shared launcher selects the configured interpreter, adds `python/src` to
`PYTHONPATH`, validates the pinned serialization dependency, and executes a
package module. Command parsing and behavior belong to tested package objects;
wrapper behavior is not duplicated in script-oriented tests. Exact staged
verification discovers every `#!/bin/sh` file under `scripts/` and validates
its syntax with `/bin/sh -n`.

## Configuration

See the [configuration guide](../../../../../userguide/configuration/) for the
Python package, Pytest, Ruff, and Mypy boundaries.
