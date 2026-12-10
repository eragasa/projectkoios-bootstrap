<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/python/implementation.json. -->

# HerdrIntegration Python implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/python/implementation.json`](../../../../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/python/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/python/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.herdr-integration.python-implementation`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `b9380bcbec2923c58a630ad4fc8aacf0a84ca10cb10bacb84dbcd0fdbf918553`

## Parent relationship

The [HerdrIntegration parent](../index.md) owns the shared integration contract. This Python overlay records reviewed-version method behavior.

## require_reviewed_version()

### Behavior

The method invokes the inherited absolute Herdr executable with `--version`, requires the exact `herdr <version>` response shape, and compares the parsed value with `HERDR_DOCUMENTATION_BASELINE`.

### Guarantees

It returns only the exact reviewed version. It does not inspect session state, change Herdr state, or infer compatibility from a range.

### Errors

`HerdrIntegrationError` is raised when Herdr fails, times out, emits malformed version output, or reports a version other than the reviewed baseline.

### Tests

`python/tests/projectkoios/bootstrap/integrations/herdr/session/test__HerdrIntegration__require_reviewed_version__preflight.py` checks accepted and rejected version evidence. The broader `test__HerdrIntegration.py` suite covers bounded command invocation failures.
