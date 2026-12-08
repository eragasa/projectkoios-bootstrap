<!-- Generated from specs/json/tasks/pi-harness-collaboration-console.json. -->

# Evolve the control console into a Pi collaboration console

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/pi-harness-collaboration-console.json`](../../specs/json/tasks/pi-harness-collaboration-console.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/pi-harness-collaboration-console.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.pi-harness-collaboration-console`
- Document version: `0.1.10`
- Status: **Draft**
- Source SHA-256: `e94074edd74856efecdcf08b332a93b2fefd5f774ca49d0f79f46492ef27622f`

## Purpose

Define the bounded work required to align Bootstrap task and architecture authority with Project Koios structured documents, add deterministic dependency and collaborator views, and prepare a browser-owned Pi session slice without creating another task, session, transcript, or workflow database.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.pi-harness-collaboration-console#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7696c43c1d448f3faf4044ab750eb4dd5d0bc7a2ec43e839fdf17e480d5fb966` | 5294 |
| `control-console-candidate` | docs/candidates/control-console.md | `b967b183e267ceaf96fb7c475f07bcea92391d916586306ced4d0c0a82a9f068` | 12497 |
| `control-console-task` | docs/tasks/control-console/index.md | `13252007d23eb39d685b1768ae2bb4ff90e3722e0ca71d075af504da4def2518` | 4269 |
| `console-runtime-task` | docs/tasks/control-console-runtime/index.md | `c6825fba93b827d37146f8d4b5534bebb5fd1c017842d0a2c2d430319ba1d202` | 1826 |

## Tasks

### `evolve-control-console` — Evolve the control console into a Pi collaboration console

Deliver one coherent local Pi harness console whose task, dependency, collaborator, and session surfaces preserve their distinct authoritative and ephemeral evidence boundaries.

- Value: `coordination`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap authority and persistence boundaries), `control-console-candidate` (Existing console candidate contract), `control-console-task` (Implemented deterministic and OpenUI slice), `console-runtime-task` (Bounded local process control)

#### Inputs

- The implemented read-only control-console candidate.
- The bounded local console process controller.
- Reviewed Bootstrap task and architecture records.
- Public Pi and pi-intercom contracts.

#### Outputs

- A validated local Pi collaboration console with deterministic task and live-evidence views.

#### Changes

- Adopt Project Koios structured document families for new Bootstrap task and architecture authority.
- Render declared task dependencies and collaborators without inferring absent facts.
- Prepare a server-owned browser Pi session vertical slice behind typed loopback contracts.

#### Acceptance

- Authoritative JSON and generated Markdown remain byte-current.
- Dependency and collaborator views use only declared or public runtime evidence.
- No browser task mutation, transcript database, workflow engine, or remote listener is introduced.

#### Non-goals

- Scheduling, Gantt semantics, critical-path claims, or automatic work dispatch.
- Attaching arbitrary running TUI sessions in the first browser-session slice.
- Inferring human presence, agent ownership, response lifecycle, or task completion.

### `establish-structured-document-authority` — Establish structured task and architecture authority

Use the Project Koios document-family configuration, schemas, semantic objects, and deterministic renderers for new Bootstrap task and architecture records.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Owner and runtime boundaries), `control-console-candidate` (Current document authority boundary)

#### Inputs

- Reviewed Bootstrap task and architecture records.
- The Project Koios document-family contracts pinned by Bootstrap.

#### Outputs

- Authoritative JSON task and architecture documents with deterministic generated Markdown.

#### Changes

- Add one document-family configuration owning source roots, output roots, and schema paths.
- Mirror the exact schemas from the pinned Project Koios revision with recorded provenance.
- Add a thin Bootstrap rendering entry point over Project Koios validators and renderers.

#### Acceptance

- Configuration validation and selected-family rendering pass without network access.
- Generated Markdown names its authoritative JSON source and exact source hash.
- Schema mirrors match the exact pinned Project Koios bytes.

#### Non-goals

- A Bootstrap-specific generic task schema.
- Runtime schema downloads or an independently maintained schema catalog.

### `derive-task-dependencies` — Derive explicit task dependencies

Derive a read-only task graph only from Project Koios dependency edges and expose graph integrity without manufacturing execution order.

- Value: `reviewability`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Task-authority and workflow-engine prohibitions), `control-console-candidate` (Read-only deterministic task-view boundary)

#### Inputs

- Authoritative JSON task and architecture documents with deterministic generated Markdown.
- Explicit task decomposition and dependency edges.

#### Outputs

- A typed dependency analysis containing declared edges, topological order, cycles, and downstream impact.

#### Changes

- Read configured authoritative Tasks JSON rather than reconstructing task semantics from Markdown.
- Validate references, self-edges, and cycles through Project Koios task semantics.
- Lay out the read-only graph with React Flow and Dagre.

#### Acceptance

- Every displayed graph edge corresponds to one authoritative dependency assertion.
- Task and array order are never presented as execution priority.
- No dates, durations, milestones, or critical path are invented.

#### Non-goals

- Task readiness or completion inference absent an authoritative contract.
- A scheduler, workflow runtime, or browser graph editor.

### `collect-collaboration-evidence` — Collect typed collaborator evidence

Keep planned human responsibility and public Pi session evidence distinct while exposing bounded coordination risks.

- Value: `safety`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Session and persistence boundaries), `control-console-candidate` (Loopback runtime and state limits)

#### Inputs

- Public pi-intercom session roster evidence.
- Reviewed task responsibility statements.
- Current repository Git evidence.

#### Outputs

- A typed collaboration snapshot separating humans, Pi sessions, and repository evidence.

#### Changes

- Add a bounded optional adapter for the public pi-intercom CLI roster.
- Read branch, HEAD, and dirty evidence through bounded argv-only Git processes with inherited Git control variables removed and deterministic safe environment values.
- Represent human presence as not inferred.
- Detect duplicate session names and explicit duplicate task claims without assigning authority.

#### Acceptance

- Unavailable session evidence is visible and does not fail the task dashboard.
- Inherited Git control variables cannot redirect repository discovery, pathspec interpretation, or trace output while collaboration evidence is collected.
- No session roster, presence record, or task claim is persisted.
- Delivery, response, ownership, and completion are not inferred from presence.

#### Non-goals

- A presence service, response tracker, collaborator database, or automatic rerouting system.
- Treating Git commits as human presence.

### `render-collaboration-dashboard` — Render the deterministic collaboration dashboard

Present task documents, dependency graphs, collaborators, live work, reviews, and risks as fixed read-only React surfaces with optional controlled OpenUI rendering.

- Value: `usability`
- Estimated size: `large`
- Requirements bindings: `control-console-candidate` (React and OpenUI authority boundary), `control-console-task` (Existing browser and renderer implementation)

#### Inputs

- A typed dependency analysis containing declared edges, topological order, cycles, and downstream impact.
- A typed collaboration snapshot separating humans, Pi sessions, and repository evidence.

#### Outputs

- A validated local Pi collaboration console with deterministic task and live-evidence views.

#### Changes

- Add Overview, Tasks, Dependencies, Collaborators, Active Work, Reviews and Handoffs, and Coordination Risks views.
- Keep task selection and authoritative generated documents available in the deterministic interface.
- Expose a controlled dependency-graph component to OpenUI without a separate layout-generation model call.
- Add a tracked real-browser end-to-end audit harness while keeping browser profiles, traces, screenshots, logs, and test results disposable outside Git.

#### Acceptance

- The dashboard remains useful when Pi, OpenUI, or pi-intercom is unavailable.
- Read-only browser interactions do not mutate repository or task state.
- Type checking, lint, tests, and production build pass.
- Real Chrome loads and navigates the production bundle without page, console, or server errors; deterministic Pi-session and OpenUI fakes exercise browser contracts without provider calls or session persistence.

#### Non-goals

- Adaptive generation for fixed application chrome.
- Browser-side task editing, approval mutation, or work dispatch.

### `add-browser-pi-session` — Add one browser-owned Pi session slice

Create or resume one server-owned Pi session, display its transcript, submit prompts, stream assistant and tool events, and abort through typed loopback contracts while retaining Pi-native persistence.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Harness and persistence boundaries), `control-console-candidate` (Pi SDK and OpenUI candidate contract)

#### Inputs

- A validated local Pi collaboration console with deterministic task and live-evidence views.
- The reviewed Pi Coding Agent SDK session and event contracts.

#### Outputs

- A browser-owned Pi session vertical slice without duplicated session or transcript persistence.

#### Changes

- Expose bounded typed HTTP and SSE contracts over Pi SDK sessions.
- Render transcript and tool events deterministically and support abort.
- Render assistant-produced OpenUI Lang only when present in the existing assistant response.

#### Acceptance

- Session resumption, event ordering, abort, and failure recovery are tested.
- Provider credentials and tool execution remain server-side.
- The application stores no second transcript or session database.

#### Non-goals

- Attaching arbitrary existing TUI sessions.
- Remote access, accounts, OAuth, browser credentials, or unrestricted filesystem tools.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `evolve-control-console` | `establish-structured-document-authority` | Establishes the authoritative document inputs and deterministic outputs used by the console. |
| `evolve-control-console` | `derive-task-dependencies` | Provides explicit dependency semantics and graph integrity evidence. |
| `evolve-control-console` | `collect-collaboration-evidence` | Provides bounded human, Pi session, and repository evidence without conflating authority. |
| `evolve-control-console` | `render-collaboration-dashboard` | Composes authoritative and ephemeral views into the deterministic browser interface. |
| `evolve-control-console` | `add-browser-pi-session` | Extends the console from coordination visibility to one Pi harness interaction slice. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `establish-structured-document-authority` | Authoritative JSON task and architecture documents with deterministic generated Markdown. | `derive-task-dependencies` | Authoritative JSON task and architecture documents with deterministic generated Markdown. | The dependency view must consume reviewed structured task documents rather than reverse-engineered Markdown. |
| `derive-task-dependencies` | A typed dependency analysis containing declared edges, topological order, cycles, and downstream impact. | `render-collaboration-dashboard` | A typed dependency analysis containing declared edges, topological order, cycles, and downstream impact. | The dashboard graph must render validated dependency analysis rather than infer relationships in the browser. |
| `collect-collaboration-evidence` | A typed collaboration snapshot separating humans, Pi sessions, and repository evidence. | `render-collaboration-dashboard` | A typed collaboration snapshot separating humans, Pi sessions, and repository evidence. | Collaborator and active-work views require a typed evidence boundary. |
| `render-collaboration-dashboard` | A validated local Pi collaboration console with deterministic task and live-evidence views. | `add-browser-pi-session` | A validated local Pi collaboration console with deterministic task and live-evidence views. | The first interactive Pi session slice should extend the validated deterministic shell rather than replace it. |
