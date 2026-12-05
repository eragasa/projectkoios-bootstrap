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

New or migrated architecture Markdown is generated from authoritative JSON
under `specs/json/architecture`. This root `README.md` is the same manual
exception used by Project Koios. Remaining legacy Bootstrap pages keep their
current authority only until migrated. Structured sources and outputs use
index-only directories:

```text
specs/json/architecture/<topic>/index.json
                          |
                          v
docs/architecture/<topic>/index.md
```

Source architecture mirrors current language and symbol ownership. Reserved
system topics use `docs/architecture/_system/<topic>/index.md`. Capability pages
describe operator-visible behavior across source and runtime boundaries.

The family roots and schema paths are owned by
`specs/json/document-families/configuration.json`. Generated Markdown must not
be edited independently.

## Current indexes

- [Structured-document authority](_system/document-authority/)
- [Task and collaboration dashboard](capabilities/task-project-dashboard/)
- [Python Bootstrap package](src/python/projectkoios/bootstrap/)
- [TypeScript control console](src/typescript/projectkoios/control/console/)

## Validation

Run from the repository root:

```bash
./scripts/render-documents --family Architecture --all --check
```

Architecture-relevant changes update authoritative JSON, implementation, and
mapped tests in the same vertical slice.
