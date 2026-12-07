<!-- Generated from specs/json/architecture/src/python/projectkoios/bootstrap/console/task-management/index.json. -->

# Python task-management application

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/python/projectkoios/bootstrap/console/task-management/index.json`](../../../../../../../../specs/json/architecture/src/python/projectkoios/bootstrap/console/task-management/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/python/projectkoios/bootstrap/console/task-management/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.python.console.task-management`
- Architecture version: `0.1.1`
- Status: **Draft**
- Source SHA-256: `ac2c57bc62c71febbba7bd2fea4b5f54d59acaa4c480faf857d9713c0420a0a1`

## Current responsibility

projectkoios.bootstrap.console.task_management is the Bootstrap application boundary for configured Tasks discovery, bounded browser projections, user-initiated task-field edits, deterministic Markdown rendering, and Git review evidence. It consumes the exact pinned mothership projectkoios.tasks validators, immutable records, graph invariants, and renderer; it defines no second Task schema or semantic package.

FastAPI owns the HTTP edit contract and invokes the synchronous application through bounded worker threads. The TypeScript peer no longer loads Tasks documents, analyzes task graphs, serves task routes, or retains a task repository implementation. React receives transport records only and remains free of authoritative Task semantics.

## Read model

- Every project or task read reloads and schema-validates the configured document-family record, requires the exact workspace source, output, and schema paths, rejects source-tree symlinks and special JSON files, enforces document count and byte limits, and delegates full source-material and graph validation to TasksDocumentValidator.
- The Python mapper preserves the existing projectkoios.control.task-project:2 and projectkoios.control.task:2 browser contracts, document ordering, source task and edge ordering, qualified identifiers, and deterministic dependency analysis.
- Task source and output identities are repository-relative. Absolute repository, Git, Pi, configuration, and temporary paths remain server-side.

## Reviewed edit boundary

GET /api/task/edit returns one editable task-field value and the SHA-256 digest of its exact authoritative source. POST /api/task/edit accepts only that qualified task identity, source digest, and exact editable field inventory. It cannot select a source path, repository root, output path, schema, document identity, task identity, graph edge, source material, status, review decision, or execution authorization.

- The source digest and exact file identity are rechecked after both temporary files are prepared and immediately before mutation, so a stale browser snapshot or intervening external replacement fails with a conflict and cannot overwrite later work.
- The proposed task mapping is inserted into the source-ordered document, checked against the pinned JSON Schema, reconstructed through TasksDocumentIndex graph semantics, and rendered through TasksDocumentRenderer before either authoritative or generated target is replaced.
- Immediately before replacement, the complete configured Tasks project is reloaded and revalidated, including source evidence, and the target source digest is checked again. The candidate source and generated output are then checked against every retained Tasks source-material reference in that current project. An edit that would stale another task document's declared digest or byte count is rejected rather than leaving the project evidence-invalid.
- Missing source material, invalid schema or graph state, path escape, symlink, special file, oversized source or rendered output, deterministic-render failure, changed source precondition, or cross-document evidence invalidation prevents the edit.
- Source and generated output parents are opened component-by-component through no-follow directory descriptors. Temporary creation, final identity checks, replacement, cleanup, and rollback operate relative to those descriptors, so a concurrent pathname-to-symlink swap cannot redirect a write.
- Post-write full-project validation and required Git evidence remain inside the edit transaction. Any caught replacement, validation, or Git-review failure restores both originals only when the targets still have the exact candidate identities and digests; otherwise the operation fails closed as an uncertain outcome rather than overwriting subsequent external work.

## Git review and authority

A successful edit returns only repository-relative affected paths, NUL-safe porcelain status, a bounded HEAD-relative textual diff, truncation state, and exact source and output digests. Git runs through the sanitized bounded argv-only Python GitClient with external diff and repository-controlled text conversion disabled. The edit does not stage, commit, push, merge, accept, prioritize, schedule, dispatch, complete, release, or publish anything. Authoritative JSON and deterministic generated Markdown remain ordinary Git working-tree files and the only durable task state.

## Source and test mapping

- `python/src/projectkoios/bootstrap/console/task_management.py`
- `python/src/projectkoios/bootstrap/console/app.py`
- `python/src/projectkoios/bootstrap/console/config.py`
- `python/src/projectkoios/bootstrap/console/server.py`
- `python/src/projectkoios/bootstrap/integrations/git/client.py`
- `python/tests/projectkoios/bootstrap/console/test__TaskManagementApplication.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleApp.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleServer.py`
- `typescript/src/projectkoios/control/console/contracts/tasks.ts`
- `typescript/apps/control/console/src/web/client.ts`
- `typescript/apps/control/console/src/server/pi-peer.ts`
- `typescript/apps/control/console/tests/e2e/console.spec.ts`
