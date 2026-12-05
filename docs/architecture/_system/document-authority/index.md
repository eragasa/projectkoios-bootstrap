<!-- Generated from specs/json/architecture/_system/document-authority/index.json. -->

# Bootstrap structured-document authority

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/_system/document-authority/index.json`](../../../../specs/json/architecture/_system/document-authority/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/_system/document-authority/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.document-authority`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `c9899342bdf151a579033c68d007bbdc5e0993a950db255c3b5fb58033d2bb85`

## Current responsibility

Bootstrap uses the Project Koios Architecture and Tasks document families for new structured records. Authoritative JSON lives beneath specs/json and deterministic Markdown mirrors it beneath docs. Generated Markdown is review output and must not be edited independently.

The single specs/json/document-families/configuration.json source owns family names, document types, source roots, output roots, and local schema paths. Rendering code consumes that configuration instead of embedding independently editable document locations.

## Schema provenance

The local document-family, Architecture, and Tasks schemas are exact mirrors of github.com/eragasa/projectkoios at Bootstrap's pinned Project Koios revision fa9711aad5a336e74fce038b497d5198e17e7d9e. Runtime rendering and validation are offline and use the configured local paths; no script installs or downloads schemas.

| Schema | Local path | SHA-256 |
| --- | --- | --- |
| Document families | specs/json/document-families/schema/v0/schema.json | 677810fc986581ee2b1f85f6c504d27da5fe3e3221b58a09479a4d14a05bab6d |
| Architecture | specs/json/architecture/schema/v0/schema.json | c879a1e59833d55999dace0514a09c80981b68b871f38138ba3770cc35573545 |
| Tasks | specs/json/tasks/schema/v0/schema.json | 88307415e0b14149c3caa7c9c7ca7e2d92f9cf4a45cd800199c8cc2ae90cb533 |

## Rendering boundary

```text
specs/json/document-families/configuration.json
  -> configured Project Koios validator
  -> semantic Architecture or Tasks document
  -> configured Project Koios renderer
  -> docs/architecture or docs/tasks Markdown
  -/> runtime download
  -/> task execution
  -/> browser mutation
```

scripts/render-documents is a thin repository wrapper. projectkoios.bootstrap.documents.rendering owns Bootstrap composition and delegates semantic validation and Markdown generation to the pinned Project Koios dependency.

## Source and test mapping

- `specs/json/document-families/configuration.json`
- `specs/json/document-families/schema/v0/schema.json`
- `specs/json/architecture/schema/v0/schema.json`
- `specs/json/tasks/schema/v0/schema.json`
- `python/src/projectkoios/bootstrap/documents/rendering.py`
- `tools/render_documents.py`
- `scripts/render-documents`
- `python/tests/projectkoios/bootstrap/documents/test__BootstrapDocumentRenderingCommand.py`
