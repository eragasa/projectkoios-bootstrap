<!-- Generated from specs/json/architecture/capabilities/task-project-dashboard/index.json. -->

# Task and collaboration dashboard

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/capabilities/task-project-dashboard/index.json`](../../../../specs/json/architecture/capabilities/task-project-dashboard/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/capabilities/task-project-dashboard/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.capability.task-project-dashboard`
- Architecture version: `0.3.1`
- Status: **Accepted**
- Source SHA-256: `6837804b0f43a78bf4f61331081faa9d11a737bbcfa998b5c3f1c5148d4cee4a`

## Operator outcome

An operator can inspect configured authoritative task documents, task nodes, explicit decomposition and dependency assertions, connected Pi sessions for the exact repository cwd, current Git evidence, and deterministic coordination warnings in one loopback browser console. The operator can also create or resume one browser-owned Pi-native session, inspect its active-branch transcript, submit prompts, observe ordered events, and abort an active run.

The deterministic dashboard remains available when Pi, OpenUI, or pi-intercom is unavailable. The adaptive task preview remains an optional user-initiated rendering of one selected typed task snapshot. Assistant-produced OpenUI from the browser session is rendered only when already present in the response and never triggers a second model call.

## Authoritative and ephemeral inputs

- `specs/json/document-families/configuration.json` declares document-family ownership and paths.
- Configured `specs/json/tasks/*.json` files are authoritative task documents.
- Configured `docs/tasks/*.md` files are deterministic generated review output.
- Git branch, HEAD, and dirty status are ephemeral repository evidence.
- The public pi-intercom roster is optional ephemeral Pi session evidence.
- Pi-native JSONL is the only durable authority for browser-owned sessions and transcripts.
- Human presence is not inferred from Git or session evidence.

## Dependency semantics

The graph renders only Project Koios dependency edges that directly bind a declared prerequisite output to a declared dependent input. Decomposition remains a distinct parent-to-child contribution relation. Task IDs and array order do not imply execution order.

The console derives deterministic topological order and downstream impact from declared dependencies. It does not derive priority, readiness, completion, dates, durations, milestones, deadlines, resource allocation, or critical path because those facts are not supplied by the current Tasks contract.

## Authority boundary

```text
authoritative task JSON -> validated typed snapshot -> deterministic React and graph views
public Pi and Git evidence -> typed collaboration snapshot -> deterministic live-evidence views
selected typed task snapshot -> disposable no-tool Pi session -> restricted OpenUI Lang -> sandboxed renderer
operator prompt -> one marked Pi-native session -> ordered bounded events -> deterministic transcript view
existing assistant OpenUI only -> sandboxed renderer
-/> task mutation
-/> workflow execution
-/> presence inference
-/> second transcript or session database
```

## Source architecture

- [TypeScript control-console implementation](../../projectkoios/bootstrap/console/control-plane/typescript/implementation.md)
- [Structured-document authority](../../_system/document-authority/index.md)
