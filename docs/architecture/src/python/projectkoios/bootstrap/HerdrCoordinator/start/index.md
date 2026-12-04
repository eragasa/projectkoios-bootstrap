# `HerdrCoordinator.start()`

## Behavior

`start()` performs the mutating startup boundary:

1. call `plan()` so argument and identity failures precede external execution;
2. call `HerdrIntegration.require_reviewed_version()`;
3. change the working directory to the canonical Bootstrap root; and
4. replace the current process with the planned Pi argv through `os.execv`.

## Guarantees

An unsupported or malformed Herdr version stops startup before `chdir` or
`execv`. The process replacement uses the same absolute Pi executable in both
`execv` arguments and preserves the plan's exact argument order.

## Errors

- `HerdrCoordinatorError` from planning.
- `HerdrIntegrationError` when Herdr execution or version evidence fails.
- operating-system errors from `chdir` or `execv` after all preflight succeeds.

The module entry point renders the two bounded domain errors without a
traceback. Operating-system failures are not disguised as policy failures.

## Tests

`python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__start__process_replacement.py`
verifies successful sequencing and failure before process mutation.
