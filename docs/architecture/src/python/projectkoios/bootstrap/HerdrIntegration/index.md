# `HerdrIntegration`

**Status:** Current candidate

**Source:** `python/src/projectkoios/bootstrap/integrations/herdr/session/continuity.py`

## Responsibility

`HerdrIntegration` is the external application boundary for inherited Herdr
environment validation, bounded CLI invocation, reviewed-version evidence, and
read-only session inspection. Project Koios coordinators compose this class
rather than owning Herdr subprocess or response parsing.

## Relevant methods

- [`require_reviewed_version()`](require_reviewed_version/) exposes the exact
  reviewed version boundary without requiring a full session inspection.
- `inspect_session()` returns validated, schema-versioned session and pane
  evidence for the separate inspection command.

The class invokes only the inherited absolute `HERDR_BIN_PATH`, forwards the
validated environment, applies a bounded timeout, and normalizes failures into
`HerdrIntegrationError`.
