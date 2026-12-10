<!-- Generated from specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/python/implementation.json. -->

# HerdrCoordinator Python implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/python/implementation.json`](../../../../../../../../specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/python/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinator/python/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.coordinators.herdr-coordinator.python-implementation`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `bec313f958ff92913ed63ce809348c2bd69635ce627bf8f572f4740122eb76f8`

## Parent relationship

The [HerdrCoordinator parent](../index.md) owns the shared class contract. This Python overlay records method algorithms and mutation sequencing.

## from_environment()

### Behavior

The class method constructs a valid coordinator from explicit process evidence:

1. resolve the supplied repository root to a canonical absolute path;
2. require `AGENTS.md` and `maps/repositories.md` at that root;
3. construct `HerdrIntegration` from the complete inherited Herdr environment;
4. resolve `pi` with the supplied executable resolver;
5. select the explicit coordinator name or the canonical default; and
6. validate and store the absolute Pi path and exact session identity.

Construction invokes neither Herdr nor Pi.

### Guarantees

A returned coordinator has a canonical Bootstrap root, a validated Herdr integration, an absolute Pi executable, and an exact Bootstrap session identity. Coordinator configuration is stored as coordinator state rather than read back from the integration during planning.

### Errors

- `HerdrCoordinatorError`, status 2: repository markers are absent or the session identity is malformed or names another repository.
- `HerdrCoordinatorError`, status 127: Pi cannot be resolved.
- `HerdrIntegrationError`: required Herdr environment evidence is absent or malformed.

### Tests

`python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__from_environment__preflight.py`

## startup_prompt()

### Behavior

The method returns the fixed startup message supplied to Pi after the option terminator. It names only startup checks and critical safety boundaries:

- tracked `AGENTS.md` and repository-map policy;
- read-only Herdr and independent pi-intercom evidence;
- task-context preflight before active-task claims or rerouting;
- explicit objective classification;
- safe Herdr detach and exact reattach evidence;
- owner routing and one writer per active repository;
- exact repository-session name and cwd targeting;
- operator authority before mutation or delegation; and
- repository-state verification before reporting completion.

Durable assignment, deferred-finding, script-reuse, ownership, and completion policy remains in `AGENTS.md` rather than being duplicated in this method.

### Guarantees

The result is deterministic and contains the reviewed Herdr documentation baseline. It reads no environment, repository file, or live session state.

### Tests

`python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__startup_prompt__required_safety_boundaries.py` checks semantic evidence and the material reduction from the former 444-word prompt.

## plan()

### Behavior

`plan()` builds the complete Pi invocation without changing directories, running Herdr, or replacing the process.

The algorithm:

1. reject a caller-supplied `--` option terminator; and
2. return `HerdrCoordinatorPlan` using the already validated session identity with argument order:

```text
<absolute pi> <caller arguments> --name <session> -- <startup prompt>
```

### Guarantees

For identical object state and arguments, the returned plan is identical. The fixed session option and prompt cannot be displaced by a caller-provided option terminator.

### Errors

`HerdrCoordinatorError` is raised when the caller supplies `--`. Repository and session-identity failures occur during coordinator construction.

### Tests

- `python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__plan__preflight.py`
- `python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__plan__invocation.py`

## start()

### Behavior

`start()` performs the mutating startup boundary:

1. call `plan()` so argument and identity failures precede external execution;
2. call `HerdrIntegration.require_reviewed_version()`;
3. change the working directory to the canonical Bootstrap root; and
4. replace the current process with the planned Pi argv through `os.execv`.

### Guarantees

An unsupported or malformed Herdr version stops startup before `chdir` or `execv`. The process replacement uses the same absolute Pi executable in both `execv` arguments and preserves the plan's exact argument order.

### Errors

- `HerdrCoordinatorError` from planning.
- `HerdrIntegrationError` when Herdr execution or version evidence fails.
- operating-system errors from `chdir` or `execv` after all preflight succeeds.

The module entry point renders the two bounded domain errors without a traceback. Operating-system failures are not disguised as policy failures.

### Tests

`python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__start__process_replacement.py` verifies successful sequencing and failure before process mutation.
