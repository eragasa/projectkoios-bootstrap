<!-- Generated from specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/index.json. -->

# HerdrCoordinator

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.coordinators.herdr-coordinator`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `70ac69a6d01d56e26dc42a37841ff6ecae57d84abf23c82e183978113f627a8e`

## Implementation source

`python/src/projectkoios/bootstrap/coordinators/herdr.py`

## Responsibility

`HerdrCoordinator` is the typed Project Koios coordinator hosted by Herdr. It owns Bootstrap repository validation, coordinator session identity, startup prompt policy, deterministic Pi planning, and startup sequencing. It composes a validated `HerdrIntegration` rather than parsing Herdr output itself.

## State

- `repository_root` is the canonical Bootstrap worktree containing `AGENTS.md` and `maps/repositories.md`.
- `herdr` is the external application integration and authoritative inherited Herdr environment.
- `pi_executable` is the absolute Pi executable used at process replacement.
- `session_name` is the validated Bootstrap `<repository>:<task>` Pi identity.

Direct construction enforces the repository markers, absolute Pi path, and session identity. `slots=True` prevents undeclared runtime state.

## Methods

- `from_environment()` constructs the coordinator from repository, Herdr, and Pi evidence without running Herdr.
- `startup_prompt()` renders the bounded coordinator policy.
- `plan()` creates an immutable Pi invocation without mutation.
- `start()` verifies Herdr and replaces the current process with Pi.
- Python method algorithms are documented in the [implementation overlay](python/implementation.md).

## Boundaries

The class does not inspect pi-intercom, open repository tabs, delegate work, write runtime state, or own raw Herdr commands. Those remain separate coordination or integration responsibilities.
