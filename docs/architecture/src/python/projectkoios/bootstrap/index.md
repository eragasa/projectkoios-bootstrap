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
| `console` | Python FastAPI authority, mothership-backed task management, collaboration evidence, Pi callback effects, immutable workspace composition, managed lifecycle, and framed Pi-peer adapter for the local control console. | [Control plane](console/control-plane/), [collaboration](console/collaboration/), [task management](console/task-management/), and [repository workspace](console/workspace/) |
| `coordination.repository` | Repository-session policy, deterministic planning, and live-launch composition. | [Named repository sessions](../../../../../candidates/named-repository-sessions.md) |
| `coordinators` | Typed Project Koios coordinator implementations that compose external integrations. | [`HerdrCoordinator`](HerdrCoordinator/) |
| `harness` | Task-context, Python-intake, and offline-artifact candidates. | Corresponding pages under `docs/candidates/`. |
| `integrations.git` | Git repository/worktree identity, bounded execution, and external Git parsing. | [`GitRepository`](integrations/git/repository/base/) |
| `integrations.herdr.session` | Herdr continuity inspection and explicit tab/pane launch operations. | [Adapter architecture](../../../../adapters.md) |
| `repository` | Preservation, summaries, and repository behavior not owned by an external integration. | Corresponding pages under `docs/candidates/`. |
| `repository.git` | Repository behavior defined specifically by the Git index and object model. | [`repository.git.staged_snapshot`](repository/git/staged_snapshot/) |
| `worktree` | Worktree inventory, preservation, and repository-set behavior. | [Adapter architecture](../../../../adapters.md) |

Detailed source pages:

- [Python FastAPI control plane](console/control-plane/)
- [Python collaboration evidence](console/collaboration/)
- [Python task-management application](console/task-management/)
- [Python repository workspace](console/workspace/)
- [`HerdrCoordinator`](HerdrCoordinator/)
- [`HerdrCoordinatorPlan`](HerdrCoordinatorPlan/)
- [`HerdrIntegration`](HerdrIntegration/)
- [`Repository`](https://github.com/eragasa/projectkoios/blob/48353c3015fa19d3e4f4c3175fd51b318d0f34c7/docs/architecture/projectkoios/repository/base/Repository/index.md)
- [`GitRepository`](integrations/git/repository/base/)
- [`GitRepositoryWorktree`](integrations/git/worktree/base/)
- [`coordination.repository.session`](coordination/repository/session/)
- [`integrations.git.client`](integrations/git/client/)
- [`integrations.git.worktree.porcelain`](integrations/git/worktree/porcelain/)
- [`integrations.herdr.session.launch`](integrations/herdr/session/launch/)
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
`PYTHONPATH`, validates the pinned repository and serialization foundations,
and executes a package module. Command parsing and behavior belong to tested package objects;
wrapper behavior is not duplicated in script-oriented tests. Exact staged
verification discovers every `#!/bin/sh` file under `scripts/` and validates
its syntax with `/bin/sh -n`.

## Configuration

See the [configuration guide](../../../../../userguide/configuration/) for the
Python package, Pytest, Ruff, and Mypy boundaries.
