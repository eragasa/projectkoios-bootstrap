# `HerdrIntegration.require_reviewed_version()`

## Behavior

The method invokes the inherited absolute Herdr executable with `--version`,
requires the exact `herdr <version>` response shape, and compares the parsed
value with `HERDR_DOCUMENTATION_BASELINE`.

## Guarantees

It returns only the exact reviewed version. It does not inspect session state,
change Herdr state, or infer compatibility from a range.

## Errors

`HerdrIntegrationError` is raised when Herdr fails, times out, emits malformed
version output, or reports a version other than the reviewed baseline.

## Tests

`python/tests/projectkoios/bootstrap/integrations/herdr/session/test__HerdrIntegration__require_reviewed_version__preflight.py`
checks accepted and rejected version evidence. The broader
`test__HerdrIntegration.py` suite covers bounded command invocation failures.
