# `projectkoios.bootstrap.harness.coordinator_startup`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/harness/coordinator_startup.py`

## Responsibility

The module validates and starts the one Project Koios multi-repository
coordinator Pi session. Typed objects own prompt rendering, launch execution,
and startup planning. The `main()` function is only the module entry-point
composition used by the thin `scripts/start-coordinator` launcher.

## Objects

### `CoordinatorStartupPrompt`

`render()` produces the deterministic prompt injected after Pi's fixed `--`
option boundary. The object receives the reviewed Herdr baseline explicitly.
The prompt contains only startup checks and critical safety boundaries; durable
assignment, ownership, deferred-finding, script-reuse, and completion policy
lives in `AGENTS.md`.

### `CoordinatorStartupCommand`

`plan()` validates, in order:

1. `HERDR_ENV=1`;
2. absence of a caller-provided Pi `--` terminator;
3. the canonical Bootstrap markers `AGENTS.md` and `maps/repositories.md`;
4. an available Pi executable resolved to an absolute path; and
5. an exact Bootstrap `<repository>:<task>` session identity.

It returns a `CoordinatorLaunch` whose argument order is caller Pi arguments,
fixed `--name`, the exact session identity, fixed `--`, and the rendered
startup prompt.

`run()` obtains that plan, requires the reviewed Herdr version, and only then
executes the launch. `CoordinatorStartupError` and `HerdrVersionError` become
bounded stderr messages and their declared exit statuses.

### `CoordinatorLaunch`

`execute()` changes to the validated Bootstrap worktree and replaces the
current process with the planned Pi executable and argument vector. It does not
spawn a child process or retain launcher runtime state.

## Guarantees and failures

Planning is deterministic for the same worktree, environment, executable
resolution, prompt, and arguments. Input failures occur before Herdr version
execution or process replacement where applicable. The prompt keeps Herdr and
pi-intercom evidence independent, preserves exact named-session and cwd rules,
and requires operator authority for mutation, delegation, pane creation, and
issue creation.

The prompt-size regression bound is 60 percent of the former 444-word prompt;
the current prompt is 194 words. Tests assert the required safety boundaries
rather than paragraph layout.

## Tests

- `python/tests/projectkoios/bootstrap/harness/test__CoordinatorStartupPrompt__render__required_safety_boundaries.py`
- `python/tests/projectkoios/bootstrap/harness/test__CoordinatorStartupCommand__plan__preflight.py`
- `python/tests/projectkoios/bootstrap/harness/test__CoordinatorStartupCommand__plan__invocation.py`
- `python/tests/projectkoios/bootstrap/harness/test__CoordinatorStartupCommand__run__preflight.py`
- `python/tests/projectkoios/bootstrap/harness/test__CoordinatorLaunch__execute__process_replacement.py`
