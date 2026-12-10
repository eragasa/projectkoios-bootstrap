<!-- Generated from specs/json/architecture/projectkoios/bootstrap/coordination/repository/session/index.json. -->

# projectkoios.bootstrap.coordination.repository.session

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/coordination/repository/session/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/coordination/repository/session/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/coordination/repository/session/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.coordination.repository-session`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `21ed38ffd2b58d24f99d31e23c0cd70f3eb3dd9a463985b3b3286580e5547da3`

## Implementation source

`python/src/projectkoios/bootstrap/coordination/repository/session.py`

## Responsibility

`RepositorySessionLauncher` combines Project Koios repository policy with the Herdr session client. It validates the target worktree and task, derives the exact Pi session name, checks for an existing session, produces a dry-run plan, and performs a live launch only when requested.

It does not send intercom messages, infer task authority, persist session state, or maintain a fork of pi-intercom.

## Construction

`from_environment()` performs checks in this order:

1. validate the inherited Herdr environment without running a command;
2. resolve `pi` from `PATH`; and
3. require the reviewed Herdr version.

This order preserves existing command-not-found behavior while keeping Herdr environment and command rules inside the integration module.

## Planning algorithm

`plan()`:

1. constructs a canonical `GitRepositoryWorktree` from the absolute root;
2. requires the Bootstrap coordination marker `AGENTS.md`;
3. validates the lowercase kebab-case task slug;
4. validates the repository directory name and derives `<repository>:<task>`;
5. lists current-workspace tabs and rejects an exact existing label, including validated pane and cwd details; and
6. asks `HerdrSessionClient` for the exact tab-create plan.

The returned `RepositorySessionPlan` contains canonical paths, the task and session name, focus choice, workspace, resolved executables, and exact `herdr tab create` arguments. It contains no tab or pane identifier. `to_dict()` emits contract `projectkoios.bootstrap.repository-session-plan`, schema version `1`, and `kind: "plan"`; sorted JSON serialization makes identical inputs byte-stable.

## Live-launch algorithm

`open()` always calls `plan()` first. It then creates the planned tab, validates Herdr's returned identifiers, and starts:

```text
<resolved-pi> --name <repository>:<task>
```

in the returned root pane. If Pi cannot be started after tab creation, the tab is left intact and the error names both the tab and pane. The launcher never silently closes or reuses that tab.

## Failures and invariants

`RepositorySessionError` is the only operator-facing error from this module. It preserves integration exit codes and bounds externally derived text. Invalid inputs fail before tab creation. Dry-run and live launch share the same `plan()` path, so their repository, task, duplicate, executable, workspace, and version checks cannot diverge.

The command-line entry point prints one sorted JSON document on success and one bounded error on stderr on failure. `--dry-run` selects `plan()`; omitting it selects `open()`.

## Tests

- `python/tests/projectkoios/bootstrap/coordination/repository/test__RepositorySessionLauncher__plan.py`
- `python/tests/projectkoios/bootstrap/coordination/repository/test__RepositorySessionLauncher__open.py`
- `python/tests/projectkoios/bootstrap/integrations/git/worktree/test__GitRepositoryWorktree.py`
- `python/tests/projectkoios/bootstrap/integrations/herdr/session/test__HerdrSessionClient.py`
