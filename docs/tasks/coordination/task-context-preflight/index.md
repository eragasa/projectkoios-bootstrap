# Verify task context across linked worktrees

## Ask

Before reporting the next task, claiming that a task record is missing, creating
a replacement task, or rerouting owner work, derive one exact task-context
pointer from all linked Git worktrees, their `docs/tasks` records, and the live
pi-intercom roster.

The failure that motivated this task occurred because only the primary and one
consumer worktree were searched. An existing feature worktree already contained
the durable task set, implementation, private artifact pointer, and active owner
session. The incomplete search caused contradictory ownership routing and a
proposal to create a duplicate task.

## Delivered boundary

`./scripts/task-context` and the installed `projectkoios-task-context` entry
point use the process-facing adapter `projectkoios.bootstrap.cli.adapter` to
launch one lifecycle-bound TypeScript bridge peer. The peer uses
`@projectkoios/pi-git` pinned at
`362fc89914f42c98421112d01a27083a4e6eca03` and the pi-intercom CLI to:

1. run `git worktree list --porcelain -z` for the owner repository;
2. inventory bounded Markdown records beneath `docs/tasks` in every existing
   linked worktree; and
3. query the live broker with `pi-intercom list --json`.

During `taskContext.resolve`, the peer initiates the typed
`taskContext.compose` callback with the neutral evidence and exact request. The
pure Python library module `projectkoios.bootstrap.harness.task.context`
performs no Git execution, filesystem traversal, CLI parsing, or pi-intercom
invocation. It validates the supplied evidence, selects and verifies the exact
owner repository, registered
worktree, branch, HEAD, tracked task path, session name/CWD, and external
artifact root (or an explicit declaration that no artifact root applies), and
composes canonical content-addressed output. The command fails with exit code 3
when `--require-verified` is requested and any field is missing, ambiguous,
inconsistent, or unsafe.

Example:

```bash
./scripts/task-context \
  --repository-root /absolute/path/to/projectkoios-references \
  --worktree /absolute/path/to/projectkoios-references-layout-review \
  --task-path docs/tasks/layout-review-assistance/index.md \
  --owner projectkoios-references \
  --session projectkoios-references:layout-review \
  --artifact-root /absolute/private/artifact/root \
  --require-verified
```

Use `--no-artifact-root` only when the selected task explicitly has no private
or generated artifact root.

## Bridge contract

The Python and TypeScript peers exchange JSON-RPC 2.0 messages with
`Content-Length` framing over the child process's stdio. Protocol version 1
allows only explicit operations: `bridge.initialize`,
`taskContext.resolve`, `taskContext.compose`, `bridge.cancel`, and
`bridge.shutdown`. Either peer may initiate a request, but arbitrary Python or
TypeScript invocation is not exposed.

The transport bounds frames at 64 MiB, headers at 8 KiB, concurrent requests at
16, callback depth at 8, and operation time. Cancellation propagates to active Git and pi-intercom
processes. Malformed framing, duplicate or invalid messages, unknown response
identities, and premature peer exit fail closed. The TypeScript child exists
only for one CLI invocation and is shut down or terminated with its Python
parent; it is not a daemon, service, browser API, transcript store, task state
store, or workflow authority. Both implementations exercise the shared
`specs/json/bridge/task-context-v1.json` conformance fixture.

## Linked-worktree scaling correction

A preservation probe of `projectkoios-workflow` found 26 registered worktrees
whose task records required 7.36 MiB of physical reads but represented only
0.98 MiB of unique content. The original single 4 MiB aggregate bound therefore
stopped before selection even though repeated worktree content, rather than a
large logical task registry, caused the excess.

The preflight now keeps separate fail-closed limits:

- 4 MiB for any one task record;
- 32 MiB for all physical task-record reads across registered worktrees;
- 4 MiB for distinct task-record content; and
- 10,000 task files for the emitted registry records.

Repeated bytes still produce one record per worktree and path, so branch, HEAD,
tracking, and dirty-content differences remain inspectable. Only identical file
content is counted once toward the unique-content bound. Physical reads remain
separately bounded, so duplicated worktrees cannot turn the command into an
unlimited scan.

## Durable registry interpretation

The durable registry is the distributed set of reviewed `docs/tasks` files in
linked worktrees. The command derives a fresh canonical registry view and task
pointer from those records plus live session evidence. It does **not** create a
second mutable active-task database, work queue, checkpoint store, generated
handoff store, or repository-owned live-session registry.

A caller may retain the canonical output outside Git. Compaction and handoff
summaries must preserve the exact `task_context_id` and the selected repository,
worktree, branch, HEAD, task path, artifact root, owner, and session/CWD. A
later coordinator must rerun the command rather than assume that the old live
session or Git evidence remains current.

## Routing rule

A coordinator must not:

- answer “what is next” with a repository task;
- claim that no durable task exists;
- create a replacement or duplicate task; or
- reroute an existing owner task

until it has run a cross-worktree discovery preflight. Rerouting an existing
active task requires a verified pointer. A missing-task claim must cite the
fresh registry ID and the searched worktrees rather than a search of only the
primary checkout.

The command is read-only. It does not open sessions, write task records, update
branches, mutate artifacts, or authorize implementation.

## Validation

- verified selection across a feature worktree and a session whose CWD is a
  different registered worktree;
- complete task discovery in every linked worktree;
- identical records repeated across worktrees count once toward the logical
  content bound while retaining separate registry entries;
- per-file, physical-scan, unique-content, and file-count limits fail closed
  independently;
- missing selections fail closed under `--require-verified`;
- an artifact root inside any registered worktree is rejected;
- duplicate live session names are rejected;
- explicit no-artifact tasks can be represented without inventing a path;
- malformed intercom output fails closed;
- shared Python/TypeScript bridge fixtures, bidirectional requests, framing
  bounds, request cancellation, and lifecycle shutdown pass;
- 204 Python tests plus 9 subtests, Mypy, targeted Ruff/formatting, TypeScript
  typecheck/lint/build, 32 library tests, and 14 console tests pass; and
- real read-only probes resolve the current Bootstrap task and previously
  inventoried the large Workflow linked-worktree registry without routing or
  mutating Workflow work.

## Stop conditions

Stop without routing or creating a task when Git worktree evidence is malformed,
`docs/tasks` exceeds its bounds, pi-intercom is unavailable or malformed, the
selected session is absent or ambiguous, the task is absent or untracked in the
selected worktree, the owner does not match the repository, or the artifact
root is unverified.
