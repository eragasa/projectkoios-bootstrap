<!-- Generated from specs/json/tasks/pi-agent-console-mvp.json. -->

# Deliver the Python-first Pi agent and task-management console MVP

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/pi-agent-console-mvp.json`](../../specs/json/tasks/pi-agent-console-mvp.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/pi-agent-console-mvp.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.pi-agent-console-mvp`
- Document version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `7159aff24d0eca739b4e9fcb3f71e508d5c7105a6d507ace7ae54020236c72b1`

## Purpose

Define the bounded next control-console milestone: incubate task-management application behavior in Bootstrap, make a loopback Python FastAPI service the primary control plane, keep the browser TypeScript application thin, isolate Pi SDK behavior in a deliberately small lifecycle-bound TypeScript peer, spawn or resume one repository-scoped Pi agent, support reviewed repository and task edits through Git-backed Python services, preserve canonical harness-independent task semantics in the Project Koios mothership, and retain a server-owned apartment seam for later isolated multi-tenant workspaces.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.pi-agent-console-mvp#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `6729951d61ddef6eb14dcfc7fd60adb58f97ebe19df489ba3e13425e12a93d00` | 4239 |
| `collaboration-console-baseline` | specs/json/tasks/pi-harness-collaboration-console.json | `fac4ea02fa8b79919a19941cd37741eeffe08b61645162ad50b2309e81c1fcfa` | 16759 |
| `control-console-architecture` | specs/json/architecture/src/typescript/projectkoios/control/console/index.json | `3bf83ce4ea0efd7639f352738a5a59ea86781cc41fa2f8d5e253a5960e67aa3e` | 10036 |
| `pi-sdk-notes` | docs/development/pi-sdk/README.md | `97011f475e17ba90ad04018ab674f7cf064e0d58c9a47c428d6ac63663d791ed` | 6999 |
| `browser-audit-procedure` | docs/developer/control-console-browser-audit.md | `03c4158234f1e20e5c16e348098fe99da2bb1e6d169e078d1ad3d7fd73645b7b` | 5372 |

## Tasks

### `deliver-python-first-agent-console` — Deliver the Python-first Pi agent and task-management console MVP

Evolve the validated console into the primary single-user browser Pi harness by placing task management, repository containment, Git-backed editing, apartment resolution, HTTP, and SSE in Python FastAPI while retaining only the React interface and a small Pi SDK peer in TypeScript.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap harness incubation, durable-state, owner-routing, and protected-operation boundaries), `collaboration-console-baseline` (Validated console and browser-session implementation baseline), `control-console-architecture` (Accepted current TypeScript console architecture to be migrated deliberately), `pi-sdk-notes` (Reviewed Pi SDK session, runtime, and event integration notes)

#### Inputs

- The validated read-only collaboration console and browser-owned no-tool Pi session.
- The reviewed Pi SDK session, event, and tool integration notes.
- The accepted control-console authority and persistence boundaries.

#### Outputs

- A validated Python-first single-user task-management and Pi agent console scoped to one configured repository worktree.

#### Changes

- Make the Python FastAPI process the loopback application server and service-composition authority.
- Move task catalog, graph, validated task editing, repository containment, Git evidence, and tool execution from TypeScript into Python.
- Keep the React application as a thin typed HTTP and SSE client without task-domain or repository business logic.
- Keep Pi SDK integration in a small lifecycle-bound TypeScript peer communicating with Python through explicit framed full-duplex methods and callbacks.
- Spawn or resume one repository-scoped Pi agent and make agent interaction the primary console experience.
- Keep task and source changes in Git-tracked files, conversations in Pi JSONL, and active process handles only in disposable memory.

#### Acceptance

- A user can browse and edit validated task documents, inspect repository diffs, spawn or resume the repository agent, exchange conversational comments, inspect the transcript, abort a run, refresh the browser, and recover the Pi-native session without opening a terminal.
- Python owns application policy, filesystem and Git containment, task-management behavior, HTTP, SSE, and Pi tool callback execution.
- TypeScript contains no independent task semantics, repository mutation policy, durable state, or application-server authority.
- Canonical harness-independent Task, DevelopmentTask, ArchitectureTask, and ImplementationTask semantics remain owned by the Project Koios mothership Python packages and schemas.
- Only one writable agent is active for the configured worktree and no second task, worker, transcript, comment, workflow, or tenant database is introduced.

#### Non-goals

- Migrating canonical task semantics, schemas, or generic rendering foundations out of the Project Koios mothership.
- Multi-tenant authentication, accounts, billing, quotas, apartment databases, or cross-tenant administration.
- A workflow engine, autonomous scheduler, durable worker queue, terminal emulator, PTY scraper, deployment service, or remote network listener.
- Immediate removal of the current @projectkoios/tasks TypeScript compatibility surface before FastAPI parity and exact consumer review.

### `establish-repository-apartment-context` — Establish the Python repository-apartment context

Introduce one immutable Python-owned context that identifies the configured repository worktree, task source, Git scope, Pi session scope, and future shared persistent spaces without implementing multi-tenant selection or exposing server paths to the browser.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (No hidden runtime state, independent authority, or unbounded repository access), `control-console-architecture` (Configured repository, loopback, and server-side path boundaries)

#### Inputs

- The validated read-only collaboration console and browser-owned no-tool Pi session.
- The accepted control-console authority and persistence boundaries.

#### Outputs

- A Python-owned single-repository apartment context with opaque browser identity.

#### Changes

- Add a stable configured apartment identifier and display label alongside the canonical repository worktree.
- Resolve and validate canonical repository, task-source, Pi-session, and future shared-space roots in Python service composition.
- Pass the apartment context explicitly to task, Git, repository-tool, FastAPI, and Pi-peer adapter boundaries.
- Expose only bounded apartment identity metadata to the browser and define a resolver interface whose initial implementation always returns the single configured apartment.

#### Acceptance

- Every task, repository, Git, tool, HTTP, and agent operation receives the same canonical Python apartment context.
- The browser cannot submit or override repository roots, worktree paths, Pi session directories, task roots, or shared-space paths.
- A future authenticated resolver can replace the single-apartment resolver without changing Git, task, or Pi persistence authority.
- Configuration remains loopback-only and contains no credential, account, tenant-database, or hidden runtime state.

#### Non-goals

- Multiple apartments, tenant discovery, authentication, authorization policy, invitation flows, or tenant persistence.
- A generic shared-filesystem service or browser-selected mount mechanism.

### `establish-fastapi-control-plane` — Establish the loopback FastAPI control plane

Replace the Fastify application server with a Python FastAPI process that owns browser APIs, SSE streaming, static asset delivery, service composition, cancellation, shutdown, and the lifecycle of the TypeScript Pi peer.

- Value: `architecture`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Loopback, disposable runtime, bounded control-console, and no-daemon constraints), `collaboration-console-baseline` (Existing HTTP, SSE, origin, browser, and process-controller behavior requiring parity), `browser-audit-procedure` (Production browser and cleanup evidence requirements)

#### Inputs

- A Python-owned single-repository apartment context with opaque browser identity.

#### Outputs

- A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle.

#### Changes

- Add pinned FastAPI and ASGI runtime dependencies to the Bootstrap Python package.
- Serve the built React assets and typed JSON and SSE endpoints from literal IPv4 loopback.
- Apply origin checks, body limits, timeouts, cancellation, bounded serialization, structured errors, and shutdown cleanup in Python.
- Start and stop the TypeScript Pi peer as a lifecycle-bound child of the FastAPI application rather than an independent daemon.
- Keep credentials, repository roots, Pi session paths, bridge commands, and tool implementations server-side.

#### Acceptance

- The production console starts and stops through the existing bounded process controller with FastAPI as the sole HTTP listener.
- All browser mutation routes reject disallowed origins and bounded request violations before service mutation.
- SSE event ordering, disconnect cancellation, child-process failure, and application shutdown are deterministic and tested.
- No Node or TypeScript HTTP server remains in the production path.

#### Non-goals

- Remote binding, OAuth, reverse-proxy deployment, WebSocket infrastructure, background workers, or persistent server state.
- A generic Python-to-Node package manager or reusable service supervisor.

### `move-task-management-to-python` — Move task management into Python

Incubate the task-management application in Bootstrap as Python services that consume the mothership's canonical task schemas and Python semantics, expose bounded browser projections, and apply user-initiated validated edits as ordinary Git working-tree changes.

- Value: `coordination`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Task authority, reviewed records, Git collaboration, and owner-repository boundaries), `collaboration-console-baseline` (Current task catalog, graph, and browser projection behavior), `control-console-architecture` (Current TypeScript task transport to be replaced by Python application services)

#### Inputs

- A Python-owned single-repository apartment context with opaque browser identity.
- A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle.

#### Outputs

- A Python task-management service with validated Git-backed reads, graph analysis, edits, rendering, status, and diff evidence.

#### Changes

- Use the pinned Project Koios Python task validators, renderers, records, schemas, and graph invariants as the canonical semantic dependency.
- Move task discovery, project projection, task detail, decomposition, dependency analysis, and source-evidence validation out of TypeScript.
- Add explicit user-initiated task editing with source-digest preconditions, strict schema and semantic validation, atomic contained writes, deterministic rendering, and Git diff review.
- Keep document status, review, human acceptance, execution authorization, and publication as explicit source fields or protected external decisions rather than inferred runtime state.
- Return browser transport records generated from Python domain values without reimplementing task semantics in React or the Pi peer.

#### Acceptance

- Read-only task catalog, detail, graph, and document projections remain byte- and meaning-compatible with the validated current console behavior.
- A stale source digest, invalid schema, invalid graph, missing source material, path escape, symlink, special file, or failed deterministic render prevents a task edit.
- A successful task edit changes only authoritative JSON and its deterministic generated output in the configured repository worktree and appears in Git status and diff.
- No mutable task database, progress table, review queue, comment table, or alternate task authority is created.
- Bootstrap adds application behavior without copying or claiming ownership of the mothership's generic task semantic core.

#### Non-goals

- Relocating canonical Task, DevelopmentTask, ArchitectureTask, ImplementationTask, schema, serialization, or generic renderer ownership from the mothership.
- Automatic task acceptance, prioritization, scheduling, dispatch, completion inference, merge, release, or publication.
- Maintaining a TypeScript task-domain implementation after all reviewed browser and Pi-peer consumers no longer require it.

### `extract-minimal-typescript-pi-peer` — Extract the minimal TypeScript Pi SDK peer

Reduce TypeScript Pi integration to one lifecycle-bound framed peer that owns only Pi SDK AgentSession and SessionManager handles, explicit agent methods, ordered events, and proxy tool definitions whose effects are executed by Python callbacks.

- Value: `integrity`
- Estimated size: `large`
- Requirements bindings: `pi-sdk-notes` (Reviewed AgentSession, SessionManager, runtime event, abort, and tool contracts), `bootstrap-agent-boundary` (Full-duplex bridge, server-side authority, bounded runtime, and no-daemon constraints), `control-console-architecture` (Current Pi session implementation to be extracted from the application server)

#### Inputs

- A Python-owned single-repository apartment context with opaque browser identity.
- A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle.
- The reviewed Pi SDK session, event, and tool integration notes.

#### Outputs

- A lifecycle-bound TypeScript Pi SDK peer with explicit agent operations and Python-owned tool callbacks.

#### Changes

- Define a versioned strict framed protocol with explicit initialization, capability negotiation, create, list, resume, snapshot, prompt, abort, cancellation, event, tool-callback, and shutdown behavior.
- Reuse reviewed framing, duplicate-key, frame-size, header-size, concurrency, callback-depth, cancellation, and lifecycle limits without turning the peer into arbitrary remote method invocation.
- Create and resume repository-agent sessions through Pi SDK APIs using server-supplied apartment context and opaque browser session IDs.
- Expose Pi tools only as narrow proxies whose path containment, filesystem mutation, Git behavior, and authorization decisions are performed in Python.
- Remove task loading, graph analysis, Git execution, HTTP serving, origin policy, static serving, and repository mutation from the TypeScript runtime.

#### Acceptance

- The peer can create, list, resume, prompt, stream, abort, and dispose the repository agent while Pi JSONL remains the only durable session and transcript store.
- The peer accepts no browser connection, repository root selection, arbitrary method name, arbitrary command, credential payload, or direct persistent state.
- Tool calls cross the full-duplex boundary to Python and return bounded structured results to Pi without deadlock or reordered agent events.
- Peer crash, malformed frames, cancellation, callback failure, FastAPI shutdown, and browser disconnect fail closed and release active handles.
- The production TypeScript peer remains independently testable but deliberately smaller than the Python application service.

#### Non-goals

- A TypeScript task-management service, Git policy engine, filesystem authority, HTTP server, workflow engine, daemon, or database.
- PTY scraping, pi CLI process control, arbitrary TUI attachment, unrestricted extensions, or browser-selected tools.

### `make-agent-primary-interface` — Make the repository agent the primary thin browser interface

Prioritize browser conversation with the repository agent while making React a thin FastAPI client and retaining task, dependency, collaboration, editing, diff, and risk views as Python-backed supporting surfaces.

- Value: `usability`
- Estimated size: `large`
- Requirements bindings: `collaboration-console-baseline` (Existing deterministic views, browser Pi session, and typed transport baseline), `browser-audit-procedure` (Real-browser interaction, accessibility, containment, and cleanup requirements)

#### Inputs

- A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle.
- A Python task-management service with validated Git-backed reads, graph analysis, edits, rendering, status, and diff evidence.
- A lifecycle-bound TypeScript Pi SDK peer with explicit agent operations and Python-owned tool callbacks.

#### Outputs

- A thin browser-first agent and task-management interface backed exclusively by FastAPI HTTP and SSE contracts.

#### Changes

- Make the agent view the initial console route and first navigation destination.
- Present spawn, resume, prompt, streaming transcript, activity, abort, and refresh recovery as the primary workflow.
- Add Python-backed task source editing, validation feedback, generated-document preview, repository status, and diff review without embedding domain validation in React.
- Treat conversational comments as Pi messages and avoid a separate comment store.
- Generate or validate TypeScript transport types from the FastAPI OpenAPI and event contracts rather than importing the mothership task semantic package into browser code.

#### Acceptance

- The first loaded console view lets the user spawn or resume the repository agent without opening a terminal.
- Task browsing, editing, graph, Git status, diff, agent conversation, runtime events, errors, and abort state use FastAPI contracts and recover after refresh.
- The React source contains presentation state and typed transport clients but no task graph invariants, filesystem containment, Git execution, Pi SDK lifecycle, or authorization policy.
- User comments are durable only as Pi-native transcript entries and task edits are durable only as Git-tracked source changes.
- The interface does not infer task ownership, completion, human presence, review acceptance, or external-action authorization from an active agent.

#### Non-goals

- A browser terminal emulator, generic chat database, independent task semantic model, issue tracker, or human-presence system.
- Adaptive generation of fixed navigation or application chrome.

### `enable-python-repository-tools` — Enable bounded Python repository tools for the agent

Give the repository agent the minimum reviewed capabilities needed to inspect and edit files inside its apartment while keeping containment, filesystem mutation, Git execution, and protected-operation policy in Python and keeping shell, network, commit, and push unavailable.

- Value: `safety`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Repository mutation, protected operations, reusable-tool ownership, and no-hidden-state boundaries), `control-console-architecture` (Current Git, Pi event, browser transport, and server-side credential boundaries), `pi-sdk-notes` (Reviewed Pi SDK tool and event integration notes)

#### Inputs

- A Python-owned single-repository apartment context with opaque browser identity.
- A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle.
- A lifecycle-bound TypeScript Pi SDK peer with explicit agent operations and Python-owned tool callbacks.

#### Outputs

- A reviewed Python repository-tool service for bounded read, search, edit, status, diff, and Pi tool callbacks.

#### Changes

- Implement reviewed Python read, search, exact edit, file-write, Git status, and Git diff actions against the canonical apartment context.
- Confine operations to canonical contained regular files with explicit path, symlink, file-type, size, result, concurrency, cancellation, and operation limits.
- Use bounded argv Git execution with deterministic environment and inherited GIT_* controls removed.
- Expose the actions to Pi only through explicit full-duplex callbacks initiated by the TypeScript proxy tools.
- Require one writable agent per worktree and make resulting edits ordinary uncommitted Git working-tree changes.

#### Acceptance

- The agent can read, search, edit, and inspect resulting Git status and diff without terminal access or direct TypeScript filesystem authority.
- Traversal, absolute paths, symlink escapes, special files, oversized input, oversized output, stale exact edits, cancellation, and writes outside the apartment fail closed.
- Inherited Git controls cannot redirect repository discovery, pathspec interpretation, hooks, pagers, prompts, configuration, or trace output.
- No tool can commit, push, fetch, create worktrees, change remotes, access arbitrary environment variables, call the network, or execute arbitrary subprocesses.
- Browser and Pi-peer payloads contain bounded results but no credentials, unrestricted filesystem paths, or hidden authorization state.

#### Non-goals

- Unrestricted bash, arbitrary subprocess execution, package installation, remote APIs, deployment, release, or publication.
- Automatic commit, push, merge, rebase, reset, checkout, branch deletion, or worktree lifecycle management.
- Mutation of authoritative task status or architecture records without the same explicit validated edit and protected-decision boundaries applied to human requests.

### `validate-python-first-console` — Validate the Python-first agent-console MVP

Prove the complete browser-to-FastAPI-to-Pi-peer-to-Python-tool path, task-edit safety, strict apartment containment, Pi-native recovery, Git-visible changes, and disposable runtime cleanup without provider-dependent deterministic tests or a second persistence layer.

- Value: `integrity`
- Estimated size: `large`
- Requirements bindings: `browser-audit-procedure` (Tracked real-browser harness and ephemeral artifact boundaries), `bootstrap-agent-boundary` (Validation, completion, owner-routing, and protected-operation requirements), `pi-sdk-notes` (Real Pi SDK lifecycle and event evidence boundary)

#### Inputs

- A Python-owned single-repository apartment context with opaque browser identity.
- A Python task-management service with validated Git-backed reads, graph analysis, edits, rendering, status, and diff evidence.
- A thin browser-first agent and task-management interface backed exclusively by FastAPI HTTP and SSE contracts.
- A reviewed Python repository-tool service for bounded read, search, edit, status, diff, and Pi tool callbacks.

#### Outputs

- Browser, FastAPI, Pi-peer, task-edit, containment, and persistence evidence for the Python-first console MVP.

#### Changes

- Add Python unit and ASGI integration tests, cross-language peer conformance tests, TypeScript peer tests, React tests, and real-Chrome end-to-end tests with deterministic agent and repository fixtures.
- Exercise apartment resolution, task reads and edits, rendering, spawn, resume, prompt, comments, Pi tool callbacks, file edits, status, diff, abort, cancellation, peer restart, browser refresh, containment failures, and shutdown cleanup.
- Run a production smoke audit against a disposable Git fixture and separately verify the real Pi SDK lifecycle without exposing provider credentials.
- Verify FastAPI OpenAPI and SSE transport compatibility, generated documentation, package builds, Python and TypeScript checks, and staged-snapshot integrity.
- Collect the exact operation-level parity matrix and consumer inventory required before any mothership TypeScript task-package disposition is proposed.

#### Acceptance

- Real Chrome completes the deterministic Python-first task-management and repository-agent workflow without page, console, FastAPI, peer, tool, containment, or cleanup errors.
- A validated task edit and an agent file edit change only the disposable fixture working tree and appear in bounded Git status and diff output.
- Session recovery uses Pi JSONL, comments remain Pi transcript entries, tasks remain Git-tracked authoritative JSON, and no application worker, task, comment, or tenant database appears.
- Hostile paths, symlinks, inherited Git controls, stale edit digests, invalid task graphs, concurrent writable-agent attempts, malformed bridge messages, oversized payloads, and cross-origin mutations fail closed.
- FastAPI is the only production HTTP listener, the TypeScript peer has no independent application authority, and all browser, server, peer, agent, and fixture processes terminate cleanly.
- The parity matrix and exact consumer inventory are sufficient for the mothership owner to make a separate retain, deprecate, or remove decision about its TypeScript compatibility package.

#### Non-goals

- Operator visual acceptance, production deployment, remote access, multi-tenant security certification, source-package migration, or release publication.
- Automatic deletion or deprecation of mothership TypeScript exports based only on Bootstrap parity.
- Scientific validation or product claims beyond the bounded task-management and repository-agent console behavior.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `deliver-python-first-agent-console` | `establish-repository-apartment-context` | Establishes the Python-owned single-user isolation and future apartment-resolution seam. |
| `deliver-python-first-agent-console` | `establish-fastapi-control-plane` | Makes Python the browser-facing application server and lifecycle authority. |
| `deliver-python-first-agent-console` | `move-task-management-to-python` | Incubates Git-backed task-management application behavior in Bootstrap without moving canonical task semantics. |
| `deliver-python-first-agent-console` | `extract-minimal-typescript-pi-peer` | Retains only the Pi SDK-specific runtime boundary in TypeScript. |
| `deliver-python-first-agent-console` | `make-agent-primary-interface` | Provides the thin browser-first task-management and repository-agent experience. |
| `deliver-python-first-agent-console` | `enable-python-repository-tools` | Provides Python-owned repository capabilities and Pi tool callbacks. |
| `deliver-python-first-agent-console` | `validate-python-first-console` | Proves parity, containment, persistence, browser behavior, and cleanup. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `establish-repository-apartment-context` | A Python-owned single-repository apartment context with opaque browser identity. | `establish-fastapi-control-plane` | A Python-owned single-repository apartment context with opaque browser identity. | FastAPI service composition must receive one validated apartment context before exposing any browser endpoint. |
| `establish-repository-apartment-context` | A Python-owned single-repository apartment context with opaque browser identity. | `move-task-management-to-python` | A Python-owned single-repository apartment context with opaque browser identity. | Task discovery, editing, rendering, and Git evidence must be contained by the server-owned apartment. |
| `establish-fastapi-control-plane` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | `move-task-management-to-python` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | The Python task-management service is exposed to the browser only through the bounded FastAPI control plane. |
| `establish-repository-apartment-context` | A Python-owned single-repository apartment context with opaque browser identity. | `extract-minimal-typescript-pi-peer` | A Python-owned single-repository apartment context with opaque browser identity. | The Pi peer must receive its cwd and session scope from the Python-owned apartment rather than browser input. |
| `establish-fastapi-control-plane` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | `extract-minimal-typescript-pi-peer` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | FastAPI owns peer startup, callbacks, cancellation, shutdown, and browser event projection. |
| `establish-fastapi-control-plane` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | `make-agent-primary-interface` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | The thin browser application communicates only with FastAPI HTTP and SSE contracts. |
| `move-task-management-to-python` | A Python task-management service with validated Git-backed reads, graph analysis, edits, rendering, status, and diff evidence. | `make-agent-primary-interface` | A Python task-management service with validated Git-backed reads, graph analysis, edits, rendering, status, and diff evidence. | Task catalog, graph, editing, rendering, status, and diff views must be projected from Python values. |
| `extract-minimal-typescript-pi-peer` | A lifecycle-bound TypeScript Pi SDK peer with explicit agent operations and Python-owned tool callbacks. | `make-agent-primary-interface` | A lifecycle-bound TypeScript Pi SDK peer with explicit agent operations and Python-owned tool callbacks. | The browser agent experience depends on the Python-controlled Pi peer lifecycle and ordered event stream. |
| `establish-repository-apartment-context` | A Python-owned single-repository apartment context with opaque browser identity. | `enable-python-repository-tools` | A Python-owned single-repository apartment context with opaque browser identity. | Repository tools must derive every path and Git operation from the validated Python apartment. |
| `establish-fastapi-control-plane` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | `enable-python-repository-tools` | A loopback FastAPI control plane for task management, repository operations, browser events, and Pi-peer lifecycle. | Python owns tool execution, cancellation, limits, and full-duplex callback handling. |
| `extract-minimal-typescript-pi-peer` | A lifecycle-bound TypeScript Pi SDK peer with explicit agent operations and Python-owned tool callbacks. | `enable-python-repository-tools` | A lifecycle-bound TypeScript Pi SDK peer with explicit agent operations and Python-owned tool callbacks. | Pi tool requests arrive through explicit proxy callbacks from the minimal TypeScript peer. |
| `establish-repository-apartment-context` | A Python-owned single-repository apartment context with opaque browser identity. | `validate-python-first-console` | A Python-owned single-repository apartment context with opaque browser identity. | Containment and future isolation seams must be exercised in complete MVP validation. |
| `move-task-management-to-python` | A Python task-management service with validated Git-backed reads, graph analysis, edits, rendering, status, and diff evidence. | `validate-python-first-console` | A Python task-management service with validated Git-backed reads, graph analysis, edits, rendering, status, and diff evidence. | Validation must prove Python task parity and safe Git-backed editing. |
| `make-agent-primary-interface` | A thin browser-first agent and task-management interface backed exclusively by FastAPI HTTP and SSE contracts. | `validate-python-first-console` | A thin browser-first agent and task-management interface backed exclusively by FastAPI HTTP and SSE contracts. | Real-browser validation exercises the primary thin interface and FastAPI transport boundary. |
| `enable-python-repository-tools` | A reviewed Python repository-tool service for bounded read, search, edit, status, diff, and Pi tool callbacks. | `validate-python-first-console` | A reviewed Python repository-tool service for bounded read, search, edit, status, diff, and Pi tool callbacks. | End-to-end validation must prove Python-owned repository edits and full-duplex Pi tool containment. |
