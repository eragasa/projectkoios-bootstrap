<!-- Generated from specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinatorPlan/index.json. -->

# HerdrCoordinatorPlan

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinatorPlan/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinatorPlan/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/coordinators/herdr/HerdrCoordinatorPlan/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.coordinators.herdr-coordinator-plan`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `d62887649b65b91ea2ed2345c9acf2bc56b7929b7a4e2abb04e0bdee162ee39f`

## Implementation source

`python/src/projectkoios/bootstrap/coordinators/herdr.py`

## Responsibility

`HerdrCoordinatorPlan` is the immutable result of coordinator planning. It carries only the evidence required for process replacement:

- canonical `repository_root`;
- absolute `pi_executable`; and
- complete immutable `argv`.

The frozen, slotted data class has no execution method and owns no environment, subprocess, or filesystem mutation. `HerdrCoordinator.start()` consumes it at the mutation boundary.

## Tests

Plan construction and field semantics are covered by `python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__plan__invocation.py`.
