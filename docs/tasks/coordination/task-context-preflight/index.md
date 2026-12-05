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
point:

1. run `git worktree list --porcelain -z` for the owner repository;
2. inventory bounded Markdown records beneath `docs/tasks` in every existing
   linked worktree;
3. query the live broker with `pi-intercom list --json`;
4. select and verify an exact owner repository, registered worktree, branch,
   HEAD, tracked task path, session name/CWD, and external artifact root (or an explicit
   declaration that no artifact root applies);
5. fail with exit code 3 when `--require-verified` is requested and any field is
   missing, ambiguous, inconsistent, or unsafe; and
6. emit canonical JSON with content-addressed `task-registry:sha256:...` and
   `task-context:sha256:...` identities.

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
- missing selections fail closed under `--require-verified`;
- an artifact root inside any registered worktree is rejected;
- duplicate live session names are rejected;
- explicit no-artifact tasks can be represented without inventing a path;
- malformed intercom output fails closed;
- full tests, Ruff, formatting, and Mypy pass; and
- a real read-only probe resolves the current References layout-review task.

## Stop conditions

Stop without routing or creating a task when Git worktree evidence is malformed,
`docs/tasks` exceeds its bounds, pi-intercom is unavailable or malformed, the
selected session is absent or ambiguous, the task is absent or untracked in the
selected worktree, the owner does not match the repository, or the artifact
root is unverified.
