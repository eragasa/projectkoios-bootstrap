<!-- Generated from specs/json/tasks/architecture-document-topology-migration.json. -->

# Migrate Bootstrap architecture documentation to the component topology

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/architecture-document-topology-migration.json`](../../specs/json/tasks/architecture-document-topology-migration.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/architecture-document-topology-migration.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.architecture-document-topology-migration`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `5486022a5fd8a5611a7bfb1cb6fca6c3e947f16d15c090bf9190bbf64c763f09`

## Purpose

Replace Bootstrap's language-first, index-only local architecture layout with the Project Koios component-repository source-mirroring convention: shared parent architecture at the logical component, optional named concern documents, and Python or TypeScript overlays only for genuine language-specific deviations.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.architecture-document-topology-migration#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7696c43c1d448f3faf4044ab750eb4dd5d0bc7a2ec43e839fdf17e480d5fb966` | 5294 |
| `current-architecture-topology` | docs/architecture/README.md | `3677b1641025660f09755534859091e92e6933d9bcf8f8270fb63867e53a5edd` | 2024 |
| `structured-document-authority` | specs/json/architecture/_system/document-authority/index.json | `a0b35ad36774f8c8ac64e642f509fa7508be3415d5c7b49d2b312f68cc656acc` | 4750 |
| `projectkoios-core-pin` | python/pyproject.toml | `33fa083eca300d1fec47e5c364dfdb2bcd12462ea858c96953776f630fe6d370` | 1880 |

## Tasks

### `migrate-bootstrap-architecture-topology` — Migrate Bootstrap architecture documentation to the component topology

Establish one parent-first architecture hierarchy for Bootstrap components while retaining deterministic JSON authority, generated Markdown, exact implementation mappings, and optional language-specific overlays.

- Value: `maintainability`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership and cross-repository architecture boundaries), `current-architecture-topology` (Current language-first and index-only local convention to replace), `structured-document-authority` (Authoritative JSON and deterministic generated-Markdown boundary), `projectkoios-core-pin` (Exact Project Koios document-family implementation consumed by Bootstrap)

#### Inputs

- The current Bootstrap architecture source and generated-document trees.
- The current Bootstrap structured-document authority and exact Project Koios core pin.
- The operator-approved parent, concern-document, and language-overlay ownership rules.

#### Outputs

- A validated parent-first Bootstrap architecture tree with optional named concern documents and nonduplicative language overlays.

#### Changes

- Replace the language-first docs/architecture/src/python and docs/architecture/src/typescript organization with specs/json/architecture/projectkoios/bootstrap and matching docs/architecture/projectkoios/bootstrap outputs.
- Use logical package, subpackage, module, and ClassName ownership beneath the shared parent hierarchy.
- Permit index, schematics, implementation, numerics, and scientifics documents only where their concern is present.
- Create python or typescript child documents only for language-specific deviations, constraints, or implementation details.
- Document Python and TypeScript coordination, shared contracts, schemas, invariants, lifecycle, and failure semantics at the nearest shared parent.
- Preserve architecture identities and current factual content while repairing links, source mappings, and generated outputs.

#### Acceptance

- Every migrated authoritative JSON source renders to the intended same-named Markdown path through the pinned Project Koios document-family API.
- Shared architecture appears once at the parent and language overlays contain only language-specific material.
- No empty concern matrix, duplicate architecture authority, stale src/python or src/typescript output, or broken repository-relative link remains.
- Architecture rendering, task rendering, Python tests, Ruff, formatting, MyPy, TypeScript validation, and staged-snapshot verification pass.

#### Non-goals

- Change the reusable Project Koios Architecture schema, validator, renderer, or document-family path-mirroring contract.
- Change Bootstrap runtime behavior, product architecture, task semantics, release state, deployment, or publication.
- Create numerical or scientific claims that belong to another Project Koios owner.
- Create Python or TypeScript documents solely to make both language directories symmetrical.

### `define-parent-first-architecture-contract` — Define the parent-first architecture contract

Correct Bootstrap's local documentation authority so component architecture is shared at the parent and named concern or language documents are conditional rather than mandatory.

- Value: `clarity`
- Estimated size: `small`
- Requirements bindings: `current-architecture-topology` (Current Bootstrap topology statement), `structured-document-authority` (Current accepted local document authority), `projectkoios-core-pin` (Pinned named-leaf path-mirroring capability)

#### Inputs

- The current Bootstrap architecture source and generated-document trees.
- The current Bootstrap structured-document authority and exact Project Koios core pin.
- The operator-approved parent, concern-document, and language-overlay ownership rules.

#### Outputs

- A reviewed Bootstrap component-architecture topology and ownership contract.

#### Changes

- Update the Bootstrap architecture README and structured-document authority to describe source-mirrored named leaves supported by the pinned core.
- Define parent ownership of shared contracts and cross-language coordination.
- Define python and typescript overlays as optional and deviation-driven.
- Define index, schematics, implementation, numerics, and scientifics documents as optional concern records rather than a required matrix.

#### Acceptance

- The local convention no longer incorrectly generalizes the mothership-only index restriction to Bootstrap.
- The contract gives one unambiguous owner for shared, Python-specific, and TypeScript-specific architecture.
- The contract prohibits duplicated parent content and empty language or concern placeholders.

#### Non-goals

- Modify Project Koios core or establish a repository-specific document renderer.
- Migrate architecture files before the target contract is reviewed.

### `migrate-architecture-records` — Migrate architecture sources and generated outputs

Move current Bootstrap architecture records into the reviewed parent-first hierarchy without changing their factual runtime claims or creating duplicate language authorities.

- Value: `maintainability`
- Estimated size: `large`
- Requirements bindings: `current-architecture-topology` (Current source and output inventory root), `structured-document-authority` (Authoritative JSON and generated-output requirements)

#### Inputs

- A reviewed Bootstrap component-architecture topology and ownership contract.
- The current Bootstrap architecture source and generated-document trees.

#### Outputs

- Migrated authoritative architecture JSON and deterministic Markdown with repaired mappings and links.

#### Changes

- Inventory every structured and legacy Bootstrap architecture page and assign its logical parent owner.
- Move shared control-console, workspace, collaboration, task-management, bridge, and repository-tool architecture to parent component records.
- Retain Python or TypeScript overlays only where the implementation meaningfully differs from the parent.
- Split substantial schematics, implementation, numerics, or scientifics content into same-named source and output files only when applicable.
- Repair architecture IDs, links, source-and-test mappings, task source digests, and generated mirrors without leaving duplicate outputs.

#### Acceptance

- Every current architecture claim has one reviewed destination and one authoritative JSON source.
- Generated Markdown is byte-current and old language-first paths are removed only after all inbound links are repaired.
- The migration diff contains no runtime implementation change.

#### Non-goals

- Rewrite unrelated legacy prose or infer undocumented behavior.
- Create concern or language documents without substantive content.

### `validate-architecture-topology-migration` — Validate the architecture topology migration

Prove path mirroring, ownership uniqueness, link integrity, source mapping, and unchanged runtime behavior for the migrated architecture tree.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Validation, protected-operation, and owner boundaries), `structured-document-authority` (Deterministic rendering and generated-output requirements)

#### Inputs

- Migrated authoritative architecture JSON and deterministic Markdown with repaired mappings and links.
- A reviewed Bootstrap component-architecture topology and ownership contract.

#### Outputs

- Deterministic topology, rendering, link, and repository validation evidence.

#### Changes

- Add repository tests for the parent-first hierarchy, optional named concern documents, and conditional language overlays.
- Reject duplicate parent and language authority, empty overlays, stale generated Markdown, invalid paths, and broken repository-relative links.
- Run architecture and task rendering checks plus the maintained Python, TypeScript, browser, schema, and staged-snapshot validation appropriate to the changed files.
- Review the final Git diff to confirm a documentation-only migration.

#### Acceptance

- The repository validator accepts all intended named leaves and rejects obsolete or duplicate architecture paths.
- All authoritative sources and generated outputs are byte-current.
- All maintained validation passes without changing runtime behavior or external repositories.

#### Non-goals

- Use passing software checks as scientific validation or operator acceptance.
- Merge, release, deploy, publish, or delete historical branches as part of validation.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `migrate-bootstrap-architecture-topology` | `define-parent-first-architecture-contract` | Defines the shared, concern-specific, and language-specific documentation ownership rules before file migration. |
| `migrate-bootstrap-architecture-topology` | `migrate-architecture-records` | Moves current architecture authority into the reviewed parent-first source and output hierarchy. |
| `migrate-bootstrap-architecture-topology` | `validate-architecture-topology-migration` | Provides deterministic topology, rendering, link, mapping, and unchanged-behavior evidence. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `define-parent-first-architecture-contract` | A reviewed Bootstrap component-architecture topology and ownership contract. | `migrate-architecture-records` | A reviewed Bootstrap component-architecture topology and ownership contract. | The migration needs one reviewed destination and ownership rule for every current architecture record. |
| `define-parent-first-architecture-contract` | A reviewed Bootstrap component-architecture topology and ownership contract. | `validate-architecture-topology-migration` | A reviewed Bootstrap component-architecture topology and ownership contract. | Topology validation must test the reviewed contract rather than infer a convention from migrated paths. |
| `migrate-architecture-records` | Migrated authoritative architecture JSON and deterministic Markdown with repaired mappings and links. | `validate-architecture-topology-migration` | Migrated authoritative architecture JSON and deterministic Markdown with repaired mappings and links. | Repository validation exercises the exact migrated sources, outputs, and repaired mappings. |
