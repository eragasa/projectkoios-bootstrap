# `HerdrCoordinator.startup_prompt()`

## Behavior

The method returns the fixed startup message supplied to Pi after the option
terminator. It names only startup checks and critical safety boundaries:

- tracked `AGENTS.md` and repository-map policy;
- read-only Herdr and independent pi-intercom evidence;
- task-context preflight before active-task claims or rerouting;
- explicit objective classification;
- safe Herdr detach and exact reattach evidence;
- owner routing and one writer per active repository;
- exact repository-session name and cwd targeting;
- operator authority before mutation or delegation; and
- repository-state verification before reporting completion.

Durable assignment, deferred-finding, script-reuse, ownership, and completion
policy remains in `AGENTS.md` rather than being duplicated in this method.

## Guarantees

The result is deterministic and contains the reviewed Herdr documentation
baseline. It reads no environment, repository file, or live session state.

## Tests

`python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__startup_prompt__required_safety_boundaries.py`
checks semantic evidence and the material reduction from the former 444-word
prompt.
