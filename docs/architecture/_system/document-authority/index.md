<!-- Generated from specs/json/architecture/_system/document-authority/index.json. -->

# Bootstrap structured-document authority

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/_system/document-authority/index.json`](../../../../specs/json/architecture/_system/document-authority/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/_system/document-authority/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.document-authority`
- Architecture version: `0.1.5`
- Status: **Accepted**
- Source SHA-256: `058b6f147e07083bea70ff4217354a24bcd88fa7142ddf454ea34c8fb7f59279`

## Current responsibility

Bootstrap uses the Project Koios Architecture and Tasks document families for new structured records. Authoritative JSON lives beneath specs/json and deterministic Markdown mirrors it beneath docs. Generated Markdown is review output and must not be edited independently.

The single specs/json/document-families/configuration.json source owns family names, document types, source roots, output roots, and local schema paths. Rendering code consumes that configuration instead of embedding independently editable document locations.

## Schema provenance

The local document-family, Architecture, and Tasks schemas are exact mirrors of github.com/eragasa/projectkoios at Bootstrap's pinned Project Koios revision 95d44ffaa8cb03700120c92b395cbc2bc8e6367e. Runtime rendering and validation are offline and use the configured local paths; no script installs or downloads schemas.

Bootstrap-owned control-console configuration schemas are a bounded model-first exception: frozen Python DataObjectModel records are authoritative, projectkoios.json_schema at the same exact pin generates deterministic Draft 2020-12 artifacts beneath specs/json/data-objects/bootstrap, and drift checks reject independently edited schema bytes. TypeScript consumes the generated peer artifact and creates no second schema authority.

| Schema | Local path | SHA-256 |
| --- | --- | --- |
| Document families | specs/json/document-families/schema/v0/schema.json | 677810fc986581ee2b1f85f6c504d27da5fe3e3221b58a09479a4d14a05bab6d |
| Architecture | specs/json/architecture/schema/v0/schema.json | c879a1e59833d55999dace0514a09c80981b68b871f38138ba3770cc35573545 |
| Tasks | specs/json/tasks/schema/v0/schema.json | 395241e4dcf85f8d8fe1329d38046dddc8c1710991832f1a2f39652e1bf3c2a8 |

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

## Component architecture topology

Bootstrap component architecture is parent-first beneath specs/json/architecture/projectkoios/bootstrap and its mirrored docs/architecture/projectkoios/bootstrap output. The parent owns language-independent contracts and coordination. Python or TypeScript children exist only for genuine language-specific deviations, constraints, or implementation details and do not repeat the parent.

```text
<subpackage>/<component>/
  index.json
  schematics.json       # optional
  implementation.json   # optional
  numerics.json         # optional and owner-bounded
  scientifics.json      # optional and owner-bounded
  python/               # optional language overlay
  typescript/           # optional language overlay

Each source path mirrors beneath docs/architecture with only .json replaced by .md.
```

- The parent records shared contracts, invariants, schemas, lifecycle, failure semantics, and cross-language coordination.
- Named concern documents exist only when substantive content is present; no empty concern matrix is created.
- Language overlays document only their deviation or implementation mechanics and link to the parent authority.
- Numerical and scientific claims remain with the applicable implementation or domain owner.
- Existing src/python and src/typescript records remain temporary legacy authority until the tracked migration moves them; new component records use the parent-first topology.

## Source and test mapping

- `docs/architecture/README.md`
- `specs/json/document-families/configuration.json`
- `specs/json/document-families/schema/v0/schema.json`
- `specs/json/architecture/schema/v0/schema.json`
- `specs/json/tasks/schema/v0/schema.json`
- `specs/json/data-objects/bootstrap/control-console-configuration/schema/v1/schema.json`
- `specs/json/data-objects/bootstrap/control-console-peer-configuration/schema/v1/schema.json`
- `python/src/projectkoios/bootstrap/documents/rendering.py`
- `python/src/projectkoios/bootstrap/console/configuration/`
- `python/src/projectkoios/bootstrap/console/configuration_schema_command.py`
- `tools/render_documents.py`
- `scripts/render-documents`
- `python/tests/projectkoios/bootstrap/documents/test__BootstrapArchitectureTopology.py`
- `python/tests/projectkoios/bootstrap/documents/test__BootstrapDocumentRenderingCommand.py`
