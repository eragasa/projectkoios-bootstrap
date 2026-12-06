<!-- Generated from specs/json/tasks/pi-agent-console-mvp.json. -->

# Deliver the single-repository Pi agent console MVP

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/pi-agent-console-mvp.json`](../../specs/json/tasks/pi-agent-console-mvp.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/pi-agent-console-mvp.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.pi-agent-console-mvp`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `e996361f196552fd0078c1bc4bc372a8df5d6eb77dadacab17f5aaeac5d25d78`

## Purpose

Define the bounded next control-console milestone: move the practical Pi harness into a single-user browser interface that spawns or resumes Pi SDK agents inside one configured repository worktree, supports reviewed repository edits and conversational comments, preserves Git and Pi-native persistence authority, and retains a server-owned apartment seam for later isolated multi-tenant workspaces.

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

### `deliver-single-repository-agent-console` — Deliver the single-repository Pi agent console MVP

Evolve the validated control console from a no-tool browser assistant into the primary single-user Pi harness interface for spawning, resuming, conversing with, and supervising one active repository-scoped Pi SDK agent while retaining reviewed Git and Pi persistence boundaries.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap persistence, harness-incubation, and protected-operation boundaries), `collaboration-console-baseline` (Validated console and browser-session implementation baseline), `control-console-architecture` (Accepted current console authority and runtime architecture), `pi-sdk-notes` (Reviewed Pi SDK session and runtime integration notes)

#### Inputs

- The validated read-only collaboration console and browser-owned no-tool Pi session.
- The reviewed Pi SDK session, event, and tool integration notes.
- The accepted control-console authority and persistence boundaries.

#### Outputs

- A validated single-user browser Pi agent console scoped to one configured repository worktree.

#### Changes

- Make repository-scoped Pi agent interaction the primary console experience while retaining deterministic task and collaboration evidence views.
- Resolve one server-owned apartment context from tracked configuration and use it for task, Git, tool, and Pi session scope.
- Spawn or resume Pi agents through the Pi SDK rather than PTY or terminal-process scraping.
- Add a reviewed repository capability profile for bounded reading, searching, editing, status, and diff inspection.
- Keep agent handles disposable in memory, conversations in Pi JSONL, and source changes in the Git working tree.

#### Acceptance

- A user can spawn or resume the repository agent, exchange conversational comments, inspect the transcript, abort a run, refresh the browser, and recover the Pi-native session.
- A write-enabled agent can make bounded repository edits that appear as ordinary Git working-tree changes and reviewable diffs.
- Only one writable agent is active for the configured worktree.
- The browser cannot select arbitrary filesystem roots, session directories, credentials, or tool implementations.
- No second task, worker, transcript, comment, workflow, or tenant database is introduced.

#### Non-goals

- Multi-tenant authentication, accounts, billing, quotas, apartment databases, or cross-tenant administration.
- A workflow engine, autonomous scheduler, durable worker queue, or independent task authority.
- Terminal emulation, PTY scraping, unrestricted shell access, deployment, or remote network binding.

### `establish-repository-apartment-context` — Establish the single-repository apartment context

Introduce one immutable server-owned context that identifies the configured repository worktree and Pi session scope without implementing multi-tenant selection or exposing server paths to the browser.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (No hidden runtime state or independent durable authority), `control-console-architecture` (Configured repository, loopback, and server-side path boundaries)

#### Inputs

- The validated read-only collaboration console and browser-owned no-tool Pi session.
- The accepted control-console authority and persistence boundaries.

#### Outputs

- A server-owned single-repository apartment context with opaque browser identity.

#### Changes

- Add a stable configured apartment identifier and display label alongside the canonical RepositoryWorktree.
- Resolve the apartment once at server composition and pass its context explicitly to repository, collaboration, tool, OpenUI, and Pi-session services.
- Expose only bounded apartment identity metadata to the browser; keep roots, session directories, and future shared-space mounts server-side.
- Define an apartment resolver interface whose initial implementation always returns the single configured apartment.

#### Acceptance

- Every repository and agent operation receives the same canonical apartment context.
- The browser cannot submit or override repository roots, worktree paths, Pi session directories, or shared-space paths.
- A future authenticated resolver can replace the single-apartment resolver without changing Git or Pi persistence authority.
- Configuration remains loopback-only and contains no credential or user-account state.

#### Non-goals

- Multiple apartments, tenant discovery, authentication, authorization policy, invitation flows, or tenant persistence.
- A generic shared-filesystem service or browser-selected mount mechanism.

### `spawn-repository-pi-agent` — Spawn and resume the repository Pi agent

Create the repository agent through the Pi SDK with the configured apartment worktree as cwd, retain Pi SessionManager as the durable session authority, and keep only one active writable runtime handle.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `control-console-architecture` (Current browser-owned Pi session and Pi-native persistence boundary), `pi-sdk-notes` (Reviewed AgentSession, SessionManager, event, abort, and lifecycle contracts)

#### Inputs

- A server-owned single-repository apartment context with opaque browser identity.
- The reviewed Pi SDK session, event, and tool integration notes.

#### Outputs

- A Pi SDK agent lifecycle scoped to the configured repository apartment.

#### Changes

- Replace the no-tool session label with an explicit repository-agent session identity while preserving opaque session IDs.
- Create, list, resume, prompt, abort, and dispose through Pi SDK AgentSession and SessionManager APIs.
- Derive resumable sessions from Pi-native metadata for the apartment cwd instead of storing an application session registry.
- Reject a second writable runtime while the configured worktree already has an active writable agent.

#### Acceptance

- New repository-agent sessions use the canonical apartment worktree as cwd and Pi JSONL as their only durable transcript.
- Resume accepts opaque session IDs and rejects sessions outside the apartment cwd or repository-agent identity.
- Prompt concurrency, abort, shutdown disposal, bounded projection, and refresh recovery remain explicit and tested.
- No pi CLI child process, PTY protocol, terminal transcript, or application worker registry is required.

#### Non-goals

- Concurrent writable agents in one worktree.
- Automatic linked-worktree creation, process supervision, background job execution, or arbitrary TUI attachment.

### `make-agent-primary-interface` — Make the repository agent the primary browser interface

Prioritize browser conversation with the repository agent while retaining task, dependency, collaboration, and risk views as supporting evidence rather than the default experience.

- Value: `usability`
- Estimated size: `medium`
- Requirements bindings: `collaboration-console-baseline` (Existing deterministic views and browser Pi session contracts), `browser-audit-procedure` (Real-browser interaction, containment, and cleanup requirements)

#### Inputs

- A Pi SDK agent lifecycle scoped to the configured repository apartment.

#### Outputs

- A browser-first agent interaction surface with Pi-native conversation and lifecycle controls.

#### Changes

- Make the agent view the initial console route and first navigation destination.
- Present spawn, resume, prompt, streaming transcript, activity, abort, and refresh recovery as the primary workflow.
- Treat user comments as Pi conversation messages and avoid a separate comment store.
- Display the active apartment identity and repository Git evidence without exposing server paths or credentials.
- Keep deterministic task, dependency, collaborator, review, and risk views available as secondary navigation.

#### Acceptance

- The first loaded console view lets the user spawn or resume the repository agent without opening a terminal.
- Conversation, runtime events, errors, and abort state remain ordered, accessible, and recoverable after refresh.
- User comments are durable only as Pi-native transcript entries.
- The interface does not imply task ownership, completion, human presence, or execution authorization from an active agent.

#### Non-goals

- A browser terminal emulator, generic chat database, task editor, issue tracker, or human-presence system.
- Adaptive generation of fixed navigation or application chrome.

### `enable-bounded-repository-tools` — Enable bounded repository tools for the agent

Give the repository agent the minimum reviewed capabilities needed to inspect and edit files inside its apartment worktree while keeping shell, network, commit, push, and path authority outside the browser and model.

- Value: `safety`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Repository mutation, protected operations, and reusable-tool ownership boundaries), `control-console-architecture` (Server-side credentials, Git evidence, Pi session, and browser transport boundaries), `pi-sdk-notes` (Reviewed Pi SDK tool and event integration notes)

#### Inputs

- A server-owned single-repository apartment context with opaque browser identity.
- A Pi SDK agent lifecycle scoped to the configured repository apartment.

#### Outputs

- A reviewed repository tool profile for bounded read, search, edit, status, and diff operations.

#### Changes

- Construct the tool profile server-side from reviewed implementations rather than accepting tool names or paths from the browser.
- Confine file reads, searches, and edits to canonical contained regular files beneath the apartment worktree with explicit size, result, and operation limits.
- Expose read-only Git status and diff evidence through bounded argv execution with deterministic environment and inherited GIT_* controls removed.
- Require one writable agent per worktree and make resulting edits ordinary uncommitted Git working-tree changes.
- Return structured tool events and failures through the existing bounded Pi event projection.

#### Acceptance

- The agent can read, search, edit, and inspect the resulting Git status and diff without terminal access.
- Traversal, absolute paths, symlink escapes, special files, oversized input, oversized output, and writes outside the worktree fail closed.
- Inherited Git controls cannot redirect repository discovery, pathspec interpretation, hooks, pagers, prompts, or trace output.
- No tool can commit, push, fetch, create worktrees, change remotes, access arbitrary environment variables, or call the network.
- Browser payloads contain bounded tool results but no credentials, Pi paths, or unrestricted filesystem paths.

#### Non-goals

- Unrestricted bash, arbitrary subprocess execution, package installation, remote APIs, deployment, release, or publication.
- Automatic commit, push, merge, rebase, reset, checkout, branch deletion, or worktree lifecycle management.
- Mutation of authoritative task status or architecture records without a separately reviewed change.

### `validate-agent-console-mvp` — Validate the repository-agent console MVP

Prove the complete browser-to-agent-to-repository path, strict containment, Pi-native recovery, Git-visible edits, and disposable runtime cleanup without provider-dependent deterministic tests or a second persistence layer.

- Value: `integrity`
- Estimated size: `large`
- Requirements bindings: `browser-audit-procedure` (Tracked real-browser harness and ephemeral artifact boundaries), `bootstrap-agent-boundary` (Validation, completion, and protected-operation requirements), `pi-sdk-notes` (Real Pi SDK lifecycle evidence boundary)

#### Inputs

- A server-owned single-repository apartment context with opaque browser identity.
- A browser-first agent interaction surface with Pi-native conversation and lifecycle controls.
- A reviewed repository tool profile for bounded read, search, edit, status, and diff operations.

#### Outputs

- Browser, lifecycle, containment, and persistence evidence for the single-repository agent-console MVP.

#### Changes

- Extend unit, server, and real-Chrome tests with deterministic agent and repository-tool fixtures.
- Exercise spawn, resume, prompt, comment, read, search, edit, status, diff, abort, refresh recovery, containment failures, and shutdown cleanup.
- Run a production smoke audit against a disposable Git fixture and separately verify the real Pi SDK lifecycle without exposing credentials.
- Verify generated documentation, package builds, Python and TypeScript checks, and staged-snapshot integrity.

#### Acceptance

- Real Chrome completes the deterministic single-repository agent workflow without page, console, server, or containment errors.
- An edit changes only the disposable fixture working tree and appears in bounded Git status and diff output.
- Session recovery uses Pi JSONL, conversation comments remain Pi transcript entries, and no application worker or comment database appears.
- Hostile paths, symlinks, inherited Git controls, concurrent writable-agent attempts, oversized payloads, and cross-origin mutations fail closed.
- All browser, server, agent, and fixture processes terminate and leave no tracked test artifacts.

#### Non-goals

- Operator visual acceptance, production deployment, remote access, multi-tenant security certification, or release publication.
- Scientific validation or product claims beyond the bounded repository-agent console behavior.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `deliver-single-repository-agent-console` | `establish-repository-apartment-context` | Establishes the explicit single-user isolation and future apartment-resolution seam. |
| `deliver-single-repository-agent-console` | `spawn-repository-pi-agent` | Provides the Pi-native repository agent lifecycle without terminal-process emulation. |
| `deliver-single-repository-agent-console` | `make-agent-primary-interface` | Makes browser interaction with the repository agent the primary user workflow. |
| `deliver-single-repository-agent-console` | `enable-bounded-repository-tools` | Provides the reviewed repository capabilities required for practical source editing. |
| `deliver-single-repository-agent-console` | `validate-agent-console-mvp` | Proves browser, agent, repository, persistence, containment, and cleanup behavior. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `establish-repository-apartment-context` | A server-owned single-repository apartment context with opaque browser identity. | `spawn-repository-pi-agent` | A server-owned single-repository apartment context with opaque browser identity. | The agent lifecycle must be scoped by the server-owned repository apartment before sessions are created or resumed. |
| `spawn-repository-pi-agent` | A Pi SDK agent lifecycle scoped to the configured repository apartment. | `make-agent-primary-interface` | A Pi SDK agent lifecycle scoped to the configured repository apartment. | The primary browser experience requires a typed lifecycle to create, resume, stream, abort, and recover. |
| `establish-repository-apartment-context` | A server-owned single-repository apartment context with opaque browser identity. | `enable-bounded-repository-tools` | A server-owned single-repository apartment context with opaque browser identity. | Repository tools must resolve all filesystem and Git operations from the server-owned apartment context. |
| `spawn-repository-pi-agent` | A Pi SDK agent lifecycle scoped to the configured repository apartment. | `enable-bounded-repository-tools` | A Pi SDK agent lifecycle scoped to the configured repository apartment. | The reviewed repository tool profile is attached to the Pi SDK agent lifecycle rather than exposed as a browser-selected capability. |
| `establish-repository-apartment-context` | A server-owned single-repository apartment context with opaque browser identity. | `validate-agent-console-mvp` | A server-owned single-repository apartment context with opaque browser identity. | Containment and future isolation seams must be exercised in the complete MVP validation. |
| `make-agent-primary-interface` | A browser-first agent interaction surface with Pi-native conversation and lifecycle controls. | `validate-agent-console-mvp` | A browser-first agent interaction surface with Pi-native conversation and lifecycle controls. | Real-browser validation exercises the primary interaction surface and lifecycle recovery. |
| `enable-bounded-repository-tools` | A reviewed repository tool profile for bounded read, search, edit, status, and diff operations. | `validate-agent-console-mvp` | A reviewed repository tool profile for bounded read, search, edit, status, and diff operations. | End-to-end validation must prove bounded repository edits and fail-closed tool containment. |
