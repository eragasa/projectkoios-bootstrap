<!-- Generated from specs/json/architecture/src/typescript/projectkoios/control/console/index.json. -->

# TypeScript control console

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/typescript/projectkoios/control/console/index.json`](../../../../../../../specs/json/architecture/src/typescript/projectkoios/control/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/typescript/projectkoios/control/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.typescript.control-console`
- Architecture version: `0.2.0`
- Status: **Accepted**
- Source SHA-256: `9c69d4e3f1a02942d9fde8f1aca24d350bc6cb9c4ba408ece13b0dd3a2121025`

## Current responsibility

The TypeScript control console is a private Bootstrap candidate that projects configured Project Koios Tasks JSON, explicit dependency edges, bounded Git evidence, and public pi-intercom session evidence into a loopback read-only browser interface. It retains the existing user-initiated no-tool Pi and sandboxed OpenUI preview.

The console does not own task authority, session persistence, transcripts, provider credentials, workflow state, human presence, or execution authorization. Authoritative task JSON remains beneath specs/json/tasks and generated Markdown remains review output beneath docs/tasks.

## Configuration

typescript/apps/control/console/control-console.config.json owns application runtime settings and points to the single repository document-family configuration. specs/json/document-families/configuration.json owns Architecture and Tasks source roots, output roots, document types, and local schema paths.

- The server host is the literal IPv4 loopback address 127.0.0.1.
- Document count and byte limits bound task projection.
- OpenUI response size and retry limits remain application configuration.
- No runtime path installs dependencies or downloads schemas.

## Task projection

TaskRepository reads the configured document-family source, validates it and each authoritative task document against the configured exact Project Koios schemas with Ajv draft 2020-12, verifies source-material byte counts and SHA-256 digests, and enforces repository containment, symlink rejection, and configured limits.

The repository projects document-scoped task identities, decomposition assertions, and direct output-to-input dependency assertions. It validates one rooted decomposition, resolved source bindings, declared dependency outputs and inputs, and acyclic decomposition and dependency graphs. Array order is not treated as priority or execution order.

## Collaboration evidence

CollaborationRepository reads the current Git branch, HEAD, and dirty signal and optionally invokes the public pi-intercom list --json CLI with a strict timeout and bounded output. It filters the observer process and retains only sessions whose canonical cwd exactly matches the configured repository root.

Human authority and Pi sessions remain different typed records. Human presence is explicitly not inferred. Session names may expose an explicit task label, but presence does not establish task ownership, delivery, response, completion, or mutation authority. Unavailable pi-intercom evidence is a visible bounded state rather than a dashboard failure.

## Browser and dependency graph

The React application provides deterministic Overview, All Tasks, Dependencies, Collaborators, Active Work, Reviews and Handoffs, and Coordination Risks views. Task selection and graph navigation are browser presentation state only. The task inspector renders exact structured fields from the selected authoritative task node.

DependencyGraphView uses @xyflow/react for read-only graph interaction and Dagre for deterministic directed layout. Every edge comes from an authoritative Project Koios dependency assertion. The graph exposes downstream impact but does not claim readiness, completion, schedule, duration, milestones, deadlines, or critical path.

## Pi and OpenUI boundary

The existing adaptive preview still requires explicit operator actions, creates a disposable no-tool Pi SDK session, and sends only the selected typed task snapshot. Provider credentials remain server-side. The iframe renderer remains sandboxed and receives the restricted component library with no tool provider.

The restricted OpenUI library may render the controlled dependency graph component, but fixed application chrome and deterministic known layouts never require a separate model call. Malformed output remains contained and leaves the deterministic interface available.

## Source and test mapping

- `typescript/src/projectkoios/control/console/contracts/`
- `typescript/src/projectkoios/control/console/tasks/repository.ts`
- `typescript/src/projectkoios/control/console/tasks/dependencies.ts`
- `typescript/src/projectkoios/control/console/collaboration/repository.ts`
- `typescript/src/projectkoios/control/console/openui/`
- `typescript/apps/control/console/src/server/`
- `typescript/apps/control/console/src/web/`
- `typescript/tests/projectkoios/control/console/`
- `typescript/apps/control/console/tests/`
