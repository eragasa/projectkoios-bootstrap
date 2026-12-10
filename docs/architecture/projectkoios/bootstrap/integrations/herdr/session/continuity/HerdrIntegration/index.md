<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/index.json. -->

# HerdrIntegration

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/index.json`](../../../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/herdr/session/continuity/HerdrIntegration/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.herdr-integration`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `8af76daa9a703b161dbbe7da42c9ccf0f6f659cb754d17a3d110b8f3f445f12b`

## Implementation source

`python/src/projectkoios/bootstrap/integrations/herdr/session/continuity.py`

## Responsibility

`HerdrIntegration` is the external application boundary for inherited Herdr environment validation, bounded CLI invocation, reviewed-version evidence, and read-only session inspection. Project Koios coordinators compose this class rather than owning Herdr subprocess or response parsing.

## Relevant methods

- `require_reviewed_version()` exposes the exact reviewed version boundary without requiring full session inspection.
- `inspect_session()` returns validated, schema-versioned session and pane evidence for the separate inspection command.
- Python method behavior is documented in the [implementation overlay](python/implementation.md).
