# `HerdrCoordinator.plan()`

## Behavior

`plan()` builds the complete Pi invocation without changing directories,
running Herdr, or replacing the process.

The algorithm:

1. reject a caller-supplied `--` option terminator; and
2. return `HerdrCoordinatorPlan` using the already validated session identity
   with argument order:

```text
<absolute pi> <caller arguments> --name <session> -- <startup prompt>
```

## Guarantees

For identical object state and arguments, the returned plan is identical. The
fixed session option and prompt cannot be displaced by a caller-provided option
terminator.

## Errors

`HerdrCoordinatorError` is raised when the caller supplies `--`. Repository and
session-identity failures occur during coordinator construction.

## Tests

- `python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__plan__preflight.py`
- `python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__plan__invocation.py`
