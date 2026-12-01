# Project Koios bootstrap

This repository coordinates work across Project Koios repositories and
incubates bounded Project Koios-specific Pi harness candidates. It does not own
product architecture or component implementation.

## Start

1. Read `maps/repositories.md`.
2. List live Pi sessions with `pi-intercom`.
3. Classify the request as bootstrap-local, owner-repository, or
   multi-repository work.
4. Inspect only the repositories relevant to the request.
5. Ask before opening sessions or delegating unless the operator already
   authorized multi-repository execution.

## Working rules

- Route product changes to the repository that owns them.
- Keep raw source drops untracked and inspect them statically before execution.
- Extract the smallest reusable contract with sanitized fixtures and tests.
- Run multi-repository work from a Herdr-managed coordinator
  (`HERDR_ENV=1`), with one visible Pi session and one writer per repository.
- Use explicit repository paths, objectives, validation, and stop conditions
  when assigning work.
- Verify repository state before reporting completion.
- Preserve unrelated working-tree changes.
- For an authorized, bounded Bootstrap-local change, authorization includes
  implementation, validation, commit, and a normal fast-forward push to the
  current tracked branch unless the operator says `local-only` or
  `do not push`.
- Require separate direction for force pushes or history rewriting; merges or
  pull-request actions; releases, deployments, or publication; creating
  remotes or changing visibility; cross-repository mutation; and pushes when
  the remote diverged or unrelated changes are present.

## Boundaries

- Do not create a workflow engine, daemon, role system, package manager,
  installer, telemetry system, or persistent runtime database here.
- Do not store transcripts, work queues, checkpoints, generated handoffs, or
  live session state in the repository.
- Keep product decisions and implementation in their owner repositories.
- Keep stable generic Pi tooling in the operator's Pi installation or another
  explicitly accepted owner.
- Treat tracked harness code, sanitized fixtures, tests, and limitations as
  development artifacts rather than runtime state.
