# Project Koios bootstrap

This repository coordinates work across Project Koios repositories and
incubates bounded Project Koios-specific task-management and Pi harness
candidates. It does not own product architecture, the reusable
`projectkoios.tasks` semantic family, or unrelated component implementation.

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
- For every coordinated owner-repository slice that adds, copies, or renames a
  Python class-owned, artifact-owned, or package-export test module, run
  `scripts/verify-python-test-layout` with the exact repository, base and head
  revisions, source root, and test root. Require module-leaf source mirroring,
  the `constructor` token only for meaningful construction tests,
  package-level `test__init__exports.py`, and pytest evidence markers rather
  than evidence-category path layers. Do not use this check to sweep modified
  legacy paths or infer behavioral coverage;
  treat a restriction on ordinary single-leading-underscore modules as a
  separate explicit option. See
  `docs/policy/dev/python/source-mirrored-test-layout.md`.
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
- The `projectkoios` mothership owns the complete `projectkoios.tasks` vertical
  slice: `Task`, `DevelopmentTask`, `ArchitectureTask`, `ImplementationTask`,
  task-specific schemas, validation, rendering, graph primitives, fixtures,
  conformance, and compatibility-preserving evolution. The current integration
  preserves the existing schema, combined `DevelopmentTask` wire contract, and
  canonical serialization for unchanged mappings; it requires no Task-family
  schema or authoritative-document migration. Any future schema or document
  migration requires separate reviewed authorization and remains mothership-owned.
  Bootstrap may consume that API in its Python task-management application but
  must not create a second semantic package, provider, schema authority, or
  compatibility implementation. Keep FastAPI, Pi, browser, workspace, Git
  mutation, and control-console runtime behavior in Bootstrap rather than the
  reusable mothership task semantics.
- Keep stable generic Pi tooling in the operator's Pi installation or another
  explicitly accepted owner.
- Treat tracked harness code, sanitized fixtures, tests, and limitations as
  development artifacts rather than runtime state.
