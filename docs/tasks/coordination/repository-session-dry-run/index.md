# Add repository-session dry-run output

## Status

Complete. `scripts/open-repository-session --dry-run` now performs the same
environment, executable, repository, task, workspace, reviewed-version, and
exact-duplicate checks as a live launch, then emits deterministic plan JSON
without creating a tab or starting Pi.

## Ask

Add `--dry-run` to `scripts/open-repository-session` so an operator can inspect
the intended session identity and command without creating a Herdr tab or
starting Pi.

## Implemented behavior

The plan has contract
`projectkoios.bootstrap.repository-session-plan`, schema version `1`, and
`kind: "plan"`. It contains the canonical cwd, task, exact session name, focus
choice, workspace, resolved Herdr and Pi executables, and exact planned
`herdr tab create` argument vector. It contains no tab or pane identifiers.

Planning first validates the Herdr-managed environment and resolved Pi
executable, requires the reviewed Herdr version, canonicalizes the Git worktree
through
`projectkoios.bootstrap.integrations.git.worktree.base.GitRepositoryWorktree`,
requires the local
coordination marker `AGENTS.md`, validates the task and repository-derived
session name, and rejects an exact existing session using current tab and pane
evidence. Only after those checks does it construct the tab-create arguments.

The live `open()` path calls the same `plan()` method before invoking Herdr, so
input and duplicate failures cannot diverge between dry-run and live modes.

## Validation

- Repeated CLI invocations with identical inputs produce byte-identical JSON.
- A fake Herdr boundary fails the test if `tab create`, `pane run`, or another
  mutation is attempted during dry-run.
- Plan and live paths return the same invalid-input failure.
- Exact duplicate detection remains active during planning.
- Existing live-launch argument, focus, partial-failure, and JSON behavior
  remains covered.

Mapped tests:

- `python/tests/projectkoios/bootstrap/coordination/repository/test__RepositorySessionLauncher__plan.py`
- `python/tests/projectkoios/bootstrap/coordination/repository/test__RepositorySessionLauncher__open.py`
- `python/tests/projectkoios/bootstrap/integrations/herdr/session/test__HerdrSessionClient.py`
- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitRepositoryWorktree.py`

## Boundaries

The dry run is not authorization, proof of future availability, or evidence
that Pi and intercom registration will succeed. It is a Project Koios policy
layer over upstream Herdr and Pi behavior, not a fork of pi-intercom. Retire the
local launcher only after an upstream capability can preserve explicit named
spawning, equivalent fail-closed preflight, and inspectable planning without
making transport delivery a second task authority.
