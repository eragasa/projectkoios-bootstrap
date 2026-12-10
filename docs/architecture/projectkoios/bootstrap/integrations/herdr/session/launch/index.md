<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/launch/index.json. -->

# projectkoios.bootstrap.integrations.herdr.session.launch

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/launch/index.json`](../../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/launch/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/launch/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.herdr-session-client`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `cb0672268636b6ff6840f45970179f8237950cce1b64087ce392a7c3dfb6afe9`

## Implementation source

`python/src/projectkoios/bootstrap/integrations/herdr/session/launch.py`

## Responsibility

`HerdrSessionClient` owns the Herdr-specific part of repository-session launching: process-environment validation, reviewed-version checking, tab and pane commands, command execution, bounded failures, and response validation. It does not validate Project Koios repositories, tasks, session-name policy, or permission to create a tab.

## Environment and version

`from_environment()` requires `HERDR_ENV=1` plus the inherited executable, socket, workspace, tab, and pane values. The Herdr executable must be absolute. Construction does not run Herdr. The workspace format is checked immediately before a tab or pane operation, preserving the established validation order of the live launcher.

`require_reviewed_version()` separately runs the shared exact-version check. The coordination launcher resolves Pi before this call to preserve the existing failure order: invalid Herdr environment fails first, missing Pi reports command not found next, and only then is the Herdr version observed.

## Planning and execution

- `find_existing_sessions()` lists tabs in the inherited workspace, matches an exact label, and lists panes only when a tab matches.
- `plan_tab()` creates an immutable `HerdrTabPlan` containing the exact `herdr tab create` argument vector. It runs no command.
- `create_tab()` recomputes the expected plan, rejects a plan from another client or workspace, invokes Herdr, and validates the returned tab and root pane identifiers.
- `run_in_pane()` requires a pane in the inherited workspace and a non-empty argv vector before invoking `herdr pane run`.

Tab and pane list parsing requires unique, correctly formed identifiers in the expected workspace. Matching session evidence is sorted before it leaves the integration.

## Failures and side effects

`HerdrSessionError` preserves a bounded message and exit code. Timeouts, operating-system errors, nonzero Herdr exits, malformed JSON, invalid response shapes, and workspace mismatches fail visibly. Only `create_tab()` and `run_in_pane()` mutate Herdr state; construction, version checking, listing, and planning do not.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/herdr/session/test__HerdrSessionClient.py`
- `python/tests/projectkoios/bootstrap/coordination/repository/test__RepositorySessionLauncher__open.py`
- `python/tests/projectkoios/bootstrap/coordination/repository/test__RepositorySessionLauncher__plan.py`
