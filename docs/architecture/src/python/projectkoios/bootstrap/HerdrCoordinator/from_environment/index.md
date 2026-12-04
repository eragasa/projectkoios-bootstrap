# `HerdrCoordinator.from_environment()`

## Behavior

The class method constructs a valid coordinator from explicit process evidence:

1. resolve the supplied repository root to a canonical absolute path;
2. require `AGENTS.md` and `maps/repositories.md` at that root;
3. construct `HerdrIntegration` from the complete inherited Herdr environment;
4. resolve `pi` with the supplied executable resolver;
5. select the explicit coordinator name or the canonical default; and
6. validate and store the absolute Pi path and exact session identity.

Construction invokes neither Herdr nor Pi.

## Guarantees

A returned coordinator has a canonical Bootstrap root, a validated Herdr
integration, an absolute Pi executable, and an exact Bootstrap session identity.
Coordinator configuration is stored as coordinator state rather than read back
from the integration during planning.

## Errors

- `HerdrCoordinatorError`, status 2: repository markers are absent or the
  session identity is malformed or names another repository.
- `HerdrCoordinatorError`, status 127: Pi cannot be resolved.
- `HerdrIntegrationError`: required Herdr environment evidence is absent or
  malformed.

## Tests

`python/tests/projectkoios/bootstrap/coordinators/test__HerdrCoordinator__from_environment__preflight.py`
