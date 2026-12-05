# Multi-repository coordinator startup candidate

## Lifecycle

**Repeated.** The initial bounded startup was followed by independent
coordinator work that added the shared [Herdr version
preflight](../tasks/coordination/herdr-version-preflight/),
[shortened the startup
prompt](../tasks/coordination/shorten-coordinator-startup-prompt/), and
refactored startup behind `HerdrCoordinator` without changing the launch
boundary. The tracked `test__HerdrCoordinator__*` suites repeatedly exercise
planning, fail-closed preflight, exact invocation, and process replacement.
This evidence supports repeated Project Koios use, but not extraction as generic
Pi tooling or a claim that live Herdr attachment and recovery are validated.

## Purpose and contract

The candidate performs deterministic preflight and constructs the initial Pi
invocation for the Project Koios multi-repository coordination session. It:

- requires `HERDR_ENV=1` before Pi starts;
- observes `HERDR_BIN_PATH --version` and requires the exact reviewed `0.9.5`
  baseline before Pi starts;
- verifies the bootstrap repository markers;
- resolves `pi` from `PATH`;
- applies a recognizable, operator-overridable session name;
- forwards explicit Pi command-line options while preserving the launcher's
  fixed option boundary;
- supplies a bounded Project Koios startup prompt containing only initial
  checks and critical coordination safety boundaries;
- requires repository sessions to be inspected or opened with the deterministic
  `open-repository-session` helper and addressed by exact name plus cwd;
- blocks reliance on pi-intercom automatic project-pane spawning; and
- directs the running coordinator to inspect Herdr session evidence and keep
  client detach distinct from pane or server termination.

Durable assignment, deferred-finding, script-reuse, ownership, and completion
policy lives in `AGENTS.md` rather than being repeated in the injected prompt.

The executable entry point is `scripts/start-coordinator`; typed behavior is
owned by `HerdrCoordinator` and `HerdrCoordinatorPlan` in
`python/src/projectkoios/bootstrap/coordinators/herdr.py`. Herdr command and
version behavior remains in `HerdrIntegration`; see the
[source architecture](../architecture/src/python/projectkoios/bootstrap/HerdrCoordinator/).

Run it from a Herdr-managed pane:

```bash
./scripts/start-coordinator
```

Arguments are passed to Pi before the fixed session name and startup prompt:

```bash
./scripts/start-coordinator --model sonnet:high
```

The default name is `projectkoios-bootstrap:coordination`. Set
`PROJECTKOIOS_COORDINATOR_NAME` only to another `<repository>:<task>` name whose
repository component matches the canonical bootstrap root. Arguments are
explicit operator overrides, so mode-changing Pi options may
change interactive behavior. A caller-provided `--` terminator is rejected
because the launcher supplies it after the fixed session option.

## Authority and stop conditions

The launcher starts only the coordinator. The separate
[named repository-session candidate](named-repository-sessions.md) opens an
explicitly requested labeled repository tab after startup. The coordinator
launcher does not open repository tabs, start workers, delegate tasks, modify
repositories, create issues, install
dependencies, or infer an operator objective. The prompt requires the
coordinator to discover live sessions and obtain authority before those
operations.

Startup stops before invoking Pi when the process is not Herdr-managed, the
repository markers are absent, `pi` cannot be resolved, or the inherited Herdr
version observation fails or differs from the reviewed baseline. Pi and Herdr retain
ownership of session and pane behavior. The separate read-only
[Herdr session-continuity candidate](herdr-session-continuity.md) checks the
running pane after Pi starts; the launcher does not pretend to prove future
pane survival or pi-intercom connectivity.

## Replay and state

Planning is side-effect free for identical repository files, environment, and
arguments. Successful execution changes to the bootstrap root and replaces the
launcher process with Pi. The candidate writes no checkpoint, transcript,
queue, status database, or other runtime state to this repository. Pi owns its
normal session persistence outside the repository.

Repeated invocations normally create separate Pi sessions. Resuming an
existing session requires an explicit Pi session option supplied by the
operator.

## Validation and limitations

Pytest coverage includes unmanaged startup, missing repository markers, missing
Pi, a rejected caller option terminator, custom and empty session-name
overrides, absolute executable resolution, exact argument construction,
working-directory selection, process replacement, Herdr version mismatch,
retained startup safety boundaries, and a bounded prompt-size regression check.
The prompt remains materially shorter than the former 444-word version without
changing Pi argument ordering. Run:

```bash
python3.14 -m pytest -q -c python/pyproject.toml \
  python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator*.py
```

The tests mock process replacement. They do not claim that Herdr is attached,
Pi authentication is ready, pi-intercom loaded successfully, or a model will
follow the prompt. Those remain visible startup and operational checks.
Detach, reattach, server restart, pane closure, and native Pi restore semantics
are sourced from Herdr's official [persistence](https://herdr.dev/docs/persistence-remote/),
[session-state](https://herdr.dev/docs/session-state/),
[CLI](https://herdr.dev/docs/cli-reference/), and
[integration](https://herdr.dev/docs/integrations/) documentation. Immutable
`v0.9.5` source links are recorded in the continuity candidate and its code.

## Owner routing and revisit criteria

This Project Koios-specific policy belongs in this bootstrap repository while
it remains a candidate. Keep product implementation in its component owner and
cross-repository architecture in `projectkoios`. Revisit extraction only after
independent reuse shows that the mechanics, without Project Koios policy, are
stable generic Pi tooling.
