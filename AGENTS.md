# Project Koios bootstrap

This repository coordinates work across Project Koios repositories, incubates
the standalone reusable Project Koios development Task family and
task-management harness for eventual graduation to the mothership, and
incubates bounded Project Koios-specific Pi harness candidates. It does not own
product architecture or unrelated component implementation.

## Start

1. Read `maps/repositories.md`.
2. List live Pi sessions using `pi-intercom list-cwd` with an explicit
   authorized repository root; do not infer a target from a global roster.
3. Before a next-task claim, missing-task claim, duplicate-task creation, or
   owner reroute, run `scripts/task-context` across the owner repository's
   linked worktrees and retain its exact task-context pointer.
4. Classify the request as bootstrap-local, owner-repository, or
   multi-repository work.
5. Inspect only the repositories relevant to the request.
6. Ask before opening sessions or delegating unless the operator already
   authorized multi-repository execution.

## Working rules

- Route product changes to the repository that owns them.
- Keep raw source drops untracked and inspect them statically before execution.
- Extract the smallest reusable contract with sanitized fixtures and tests.
- Run multi-repository work from a Herdr-managed coordinator
  (`HERDR_ENV=1`), with one visible Pi session and one writer per repository.
- Use explicit repository paths, objectives, constraints, expected outputs,
  validation, and stop conditions when assigning work.
- Do not answer “what is next,” declare a task absent, create a replacement
  task, or reroute an active task from a primary-checkout-only search. Verify
  the repository, worktree, branch, HEAD, task path, artifact root, owner, and
  live session/CWD. Carry the resulting `task_context_id` and selected fields
  through compaction and handoff summaries, then rerun the preflight before
  relying on old live-state evidence.
- Verify repository state before reporting completion.
- Resolve every deferred finding before completion by fixing it, attaching it
  to existing owner work, requesting authority to create justified owner work,
  or explicitly closing it untracked. Do not keep a local deferred-decision
  list.
- Prefer an executable deterministic script over a pasted transcript for a
  repeatable operational sequence. Keep repository-specific scripts with their
  owner, assess reusable scripts here before reuse, and require explicit
  inputs, safety and stop behavior, validation evidence, and reuse limits.
  Scripts must not embed credentials, machine-specific defaults, or hidden
  runtime state.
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
- A bounded control-console candidate may run on loopback with disposable
  in-memory state and explicit read-only Pi sessions. It must derive task state
  from reviewed repository records, remain user initiated, and not become a
  persistent orchestration service or independent task authority.
- Do not store transcripts, work queues, checkpoints, generated handoffs, or
  live session state in the repository. Authoritative structured tasks live in
  reviewed `specs/json/tasks`; matching `docs/tasks` Markdown is generated
  review output. Task-context may identify the generated Markdown path, and its
  output remains a derived snapshot rather than a second mutable active-task
  database.
- Keep product decisions and implementation in their owner repositories.
- Incubate the complete development Task family—`Task`, `DevelopmentTask`,
  `ArchitectureTask`, `ImplementationTask`, task-specific schemas, validation,
  rendering, graph primitives, fixtures, and migration contracts—as the
  standalone `projectkoios-tasks` distribution with the stable
  `projectkoios.tasks` import namespace. Keep it independent of FastAPI, Pi,
  browser, apartment, Git mutation, and control-console runtime modules.
  Bootstrap is the incubation owner; after reviewed stability gates and
  separate cross-repository transfer authorization, move the complete
  `projectkoios.tasks` source, tests, schemas, renderers, and fixtures back into
  the mothership and retire the temporary incubation distribution. Keep the
  `projectkoios.tasks` import identity unchanged. General serialization,
  generic document foundations, and product and cross-repository architecture
  remain mothership-owned. Current mothership
  task surfaces remain supported compatibility authorities until the versioned
  cutover is separately authorized.
- Keep stable generic Pi tooling in the operator's Pi installation or another
  explicitly accepted owner.
- Treat tracked harness code, sanitized fixtures, tests, and limitations as
  development artifacts rather than runtime state.
