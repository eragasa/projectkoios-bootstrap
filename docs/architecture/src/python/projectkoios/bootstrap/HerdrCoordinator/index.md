# `HerdrCoordinator`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/coordinators/herdr.py`

## Responsibility

`HerdrCoordinator` is the typed Project Koios coordinator hosted by Herdr. It
owns Bootstrap repository validation, coordinator session identity, startup
prompt policy, deterministic Pi planning, and startup sequencing. It composes a
validated `HerdrIntegration` rather than parsing Herdr output itself.

## State

- `repository_root` is the canonical Bootstrap worktree containing `AGENTS.md`
  and `maps/repositories.md`.
- `herdr` is the external application integration and authoritative inherited
  Herdr environment.
- `pi_executable` is the absolute Pi executable used at process replacement.
- `session_name` is the validated Bootstrap `<repository>:<task>` Pi identity.

Direct construction enforces the repository markers, absolute Pi path, and
session identity.
`slots=True` prevents undeclared runtime state.

## Methods

- [`from_environment()`](from_environment/) constructs the coordinator from
  repository, Herdr, and Pi evidence without running Herdr.
- [`startup_prompt()`](startup_prompt/) renders the bounded coordinator policy.
- [`plan()`](plan/) creates an immutable Pi invocation without mutation.
- [`start()`](start/) verifies Herdr and replaces the current process with Pi.

## Boundaries

The class does not inspect pi-intercom, open repository tabs, delegate work,
write runtime state, or own raw Herdr commands. Those remain separate
coordination or integration responsibilities.
