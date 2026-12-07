<!-- Generated from specs/json/architecture/src/python/projectkoios/bootstrap/adapters/task-family/index.json. -->

# Mothership Task-family application binding

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/python/projectkoios/bootstrap/adapters/task-family/index.json`](../../../../../../../../specs/json/architecture/src/python/projectkoios/bootstrap/adapters/task-family/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/python/projectkoios/bootstrap/adapters/task-family/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.mothership-task-family-binding`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `d8d37a797a0fcd126636ba461f27ddf301dd5572d5959585c569d26799cfed20`

## Current responsibility

projectkoios.bootstrap.adapters.task_family binds Bootstrap to the canonical projectkoios.tasks API at exact reviewed mothership revision bdf34889f26b8b71f4855f1f99c9b281361f855e. It verifies the installed Project Koios distribution through its PEP 610 direct-URL metadata before exposing canonical Task, DevelopmentTask, ArchitectureTask, ImplementationTask, and TasksDocumentIndex behavior to Bootstrap application composition.

The binding delegates reconstruction and semantic behavior to the mothership package. Bootstrap defines no Task subclass, schema, validator, renderer, fixture family, mapping compatibility layer, or alternate provider. FastAPI, Pi, browser transport, repository containment, Git-backed editing, and application authorization remain Bootstrap-owned application concerns.

## Exact-revision boundary

- The Python dependency and private TypeScript compatibility package pin the same full mothership Git commit.
- The installed Python distribution must report the reviewed repository URL, requested revision, and commit identity in direct_url.json.
- The compatibility identity is projectkoios.tasks.development-task-wire@0: schema v0 with schema_version 1 and the existing combined DevelopmentTask document wire shape.
- ArchitectureTask and ImplementationTask remain canonical Python semantic identities with zero additional wire fields; TypeScript remains the DevelopmentTask compatibility mirror.
- Any future schema, document, or compatibility change requires a separately reviewed mothership contract and explicit Bootstrap pin update.

## Source and test mapping

- `python/pyproject.toml`
- `typescript/package.json`
- `typescript/package-lock.json`
- `python/src/projectkoios/bootstrap/adapters/task_family.py`
- `python/tests/projectkoios/bootstrap/adapters/test_task_family.py`
- `specs/json/architecture/_system/document-authority/index.json`
- `docs/userguide/configuration/index.md`
