# `HerdrCoordinatorPlan`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/coordinators/herdr.py`

## Responsibility

`HerdrCoordinatorPlan` is the immutable result of coordinator planning. It
carries only the evidence required for process replacement:

- canonical `repository_root`;
- absolute `pi_executable`; and
- complete immutable `argv`.

The frozen, slotted data class has no execution method and owns no environment,
subprocess, or filesystem mutation. `HerdrCoordinator.start()` consumes it at
the mutation boundary.

## Tests

Plan construction and field semantics are covered by
`python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__plan__invocation.py`.
