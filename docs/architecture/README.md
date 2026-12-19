# Current Bootstrap Architecture Documentation

## Purpose

Architecture pages describe Bootstrap-local code and capabilities that exist in
the containing Git tree. They are not plans, task state, or a decision ledger.
Git history carries rationale; current generated indexes carry architecture
authority.

## Ownership

Bootstrap owns only its coordination mechanics and bounded Project Koios Pi
harness candidates. Product and cross-repository architecture remains owned by
`projectkoios`. Each implementation owner retains its package, module, class,
and implementation documentation.

## Authoritative sources and topology

New or migrated component architecture Markdown is generated from authoritative
JSON under `specs/json/architecture`. This root `README.md` and explicitly
manual navigation or proposed-candidate pages remain exceptions.
The configured Project Koios document family mirrors each source path and
replaces only its `.json` suffix with `.md`; named leaves are supported without
a Bootstrap-specific renderer.

Bootstrap component architecture is parent-first:

```text
specs/json/architecture/projectkoios/bootstrap/<subpackage>/<component>/
  index.json
  schematics.json
  implementation.json
  numerics.json
  scientifics.json
  python/
    index.json
    schematics.json
    implementation.json
    numerics.json
    scientifics.json
  typescript/
    index.json
    schematics.json
    implementation.json
    numerics.json
    scientifics.json

                         mirrors to

docs/architecture/projectkoios/bootstrap/<subpackage>/<component>/
  index.md
  schematics.md
  implementation.md
  numerics.md
  scientifics.md
  python/<same optional leaves>.md
  typescript/<same optional leaves>.md
```

The parent owns language-independent contracts, invariants, schemas, lifecycle,
failure semantics, and coordination between implementations. A `python` or
`typescript` child exists only for a genuine language-specific deviation,
constraint, or implementation detail and must not repeat the parent. Named
concern leaves are optional; do not create empty documents to complete a
matrix. Numerical and scientific claims remain with their applicable owner.

Reserved system topics use `docs/architecture/_system/<topic>/index.md`.
Capability pages describe operator-visible behavior across source and runtime
boundaries. Component records use the parent-first hierarchy; no language-first
architecture source root is authoritative.

The family roots and schema paths are owned by
`specs/json/document-families/configuration.json`. Generated Markdown must not
be edited independently.

## Current indexes

- [Structured-document authority](_system/document-authority/)
- [Task and collaboration dashboard](capabilities/task-project-dashboard/)
- [Bootstrap package](projectkoios/bootstrap/)
- [Mothership Task-family binding](projectkoios/bootstrap/adapters/task-family/)
- [Collaboration evidence](projectkoios/bootstrap/console/collaboration/)
- [Control-console control plane](projectkoios/bootstrap/console/control-plane/)
- [TypeScript control-console implementation](projectkoios/bootstrap/console/control-plane/typescript/implementation.md)
- [Task-management application](projectkoios/bootstrap/console/task-management/)
- [Repository workspace](projectkoios/bootstrap/console/workspace/)
- [Workflow external-effect contract](projectkoios/bootstrap/integrations/workflow/external-effect-contract/)
- [Task-context bridge](projectkoios/bootstrap/task/context/)

## Validation

Run from the repository root:

```bash
./scripts/render-documents --family Architecture --all --check
./scripts/verify-architecture-topology
```

The topology validator statically checks parent-first paths, authority
uniqueness, substantive overlays, exact generated mirrors, and
repository-relative link integrity without importing documented owner code.

Architecture-relevant changes update authoritative JSON, implementation, and
mapped tests in the same vertical slice.
