<!-- Generated from specs/json/tasks/task-context-preflight-bridge.json. -->

# Establish the full-duplex task-context bridge

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/task-context-preflight-bridge.json`](../../specs/json/tasks/task-context-preflight-bridge.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/task-context-preflight-bridge.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.task-context-preflight-bridge`
- Document version: `0.1.1`
- Status: **Accepted**
- Source SHA-256: `fdcccba7460b140a9a91f5ba4c6185d26f6226fb5dec00d8ef55b7690346e963`

## Purpose

Define the bounded bridge-first task-context implementation that collects neutral Git and pi-intercom evidence in TypeScript, composes the exact pointer in pure Python, preserves linked-worktree scaling limits, and creates no second task, workflow, session, or transcript authority.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.task-context-preflight-bridge#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `70aac6fabaae429d343f4ea5e99bcb54788353da337a9a3bbbba1f1cd7d767c6` | 5447 |
| `legacy-task-context-requirements` | docs/tasks/coordination/task-context-preflight/index.md | `8220cbeffea5e660d1d6c5d1e8dca0a53fe7c94ca8a6393772ebc94ebf8a4b51` | 4280 |

## Tasks

### `establish-task-context-bridge` — Establish the full-duplex task-context bridge

Replace direct Python evidence collection with one lifecycle-bound, versioned, bidirectional Python and TypeScript bridge while retaining a fail-closed exact task-context pointer.

- Value: `coordination`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap authority, persistence, and cross-repository boundaries), `legacy-task-context-requirements` (Existing exact task-context preflight and scaling requirements)

#### Inputs

- The linked-worktree task-context requirements and scaling correction.
- The reviewed read-only @projectkoios/pi-git integration.
- The public pi-intercom roster contract.
- The shared Project Koios typed-record serialization foundation.

#### Outputs

- A validated full-duplex task-context bridge and exact canonical pointer composition boundary.

#### Changes

- Pin @projectkoios/pi-git to commit 583e2687f74f7b0abe5ba37733208623cd1602fd.
- Move Git and pi-intercom evidence collection to TypeScript.
- Keep Python task-context logic limited to supplied-evidence validation, selection, and pointer composition.
- Keep scripts/task-context and projectkoios-task-context as thin process-facing adapters.

#### Acceptance

- The production task-context operation exercises requests in both bridge directions.
- Verified and unverified exit behavior remains fail closed.
- The Workflow preservation probe inventories 26 worktrees and 1,184 task records without modifying Workflow.
- No browser contract exposes the bridge or server-side paths.

#### Non-goals

- A daemon, workflow engine, task database, session registry, transcript store, or arbitrary remote method invocation.
- Workflow feature implementation, reconciliation, reset, merge, rebase, deletion, or release.
- Publication of @projectkoios/pi-git or a new SDK package.

### `collect-neutral-evidence` — Collect bounded neutral evidence in TypeScript

Collect repository, worktree, task-file, HEAD, tracking, and live-session facts without assigning Project Koios task meaning inside the Git integration.

- Value: `integrity`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Read-only evidence and owner-routing boundaries), `legacy-task-context-requirements` (Cross-worktree discovery and scaling limits)

#### Inputs

- The linked-worktree task-context requirements and scaling correction.
- The reviewed read-only @projectkoios/pi-git integration.
- The public pi-intercom roster contract.

#### Outputs

- Bounded neutral Git, task-file, and live-session evidence.

#### Changes

- Use argv-based Git execution with inherited GIT_* control variables stripped, deterministic environment, disabled prompts and pagers, timeout, cancellation, and bounded output.
- Parse NUL-delimited worktree evidence and inventory literal docs/tasks prefixes.
- Read regular non-symlink task files with independent per-file, physical-scan, unique-content, and file-count limits.
- Invoke pi-intercom only in the server-side TypeScript peer.

#### Acceptance

- Newline-bearing paths remain intact.
- Ignored untracked files remain outside the @projectkoios/pi-git inventory contract.
- The four task-registry limits fail independently and repeated bytes count once toward unique content.
- Cancellation terminates active Git or pi-intercom collection.

#### Non-goals

- Project Koios task selection or owner routing inside @projectkoios/pi-git.
- Filesystem mutation, Git ref mutation, task editing, or session creation.

### `compose-pure-task-context` — Compose the task context from supplied evidence

Validate the typed evidence and exact request, select the worktree, task, owner, artifact-root disposition, and session, and emit canonical content-addressed records without process or filesystem behavior.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Task authority and durable-state boundaries), `legacy-task-context-requirements` (Exact pointer verification requirements)

#### Inputs

- Bounded neutral Git, task-file, and live-session evidence.
- The shared Project Koios typed-record serialization foundation.

#### Outputs

- A pure canonical task registry and exact task-context pointer.

#### Changes

- Represent requests, evidence, and output with BaseTypedRecord.
- Reject inconsistent worktree, task, HEAD, branch, digest, session, owner, and artifact-root evidence.
- Derive task-registry and task-context SHA-256 identities through canonical Project Koios serialization.
- Return exit code 3 when require-verified is requested and any verification check fails.

#### Acceptance

- The composition module imports no subprocess execution, Git client, filesystem traversal, or pi-intercom invocation.
- Equivalent supplied evidence produces byte-identical output.
- Tracked task selection, live-session uniqueness, existing worktree evidence, and external artifact roots are verified explicitly.

#### Non-goals

- CLI parsing, stdout or stderr rendering, child-process lifecycle, or evidence collection.
- A second mutable registry or stored live-session snapshot.

### `validate-bridge-and-scale` — Validate bridge conformance and linked-worktree scale

Prove strict framed transport behavior, bidirectional named operations, lifecycle shutdown, cancellation, pure composition, deterministic rendering, and the large Workflow read-only probe.

- Value: `safety`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Validation, push, and cross-repository mutation boundaries), `legacy-task-context-requirements` (Workflow scaling and fail-closed stop conditions)

#### Inputs

- Bounded neutral Git, task-file, and live-session evidence.
- A pure canonical task registry and exact task-context pointer.

#### Outputs

- Cross-language conformance, repository validation, and read-only Workflow scaling evidence.

#### Changes

- Add a shared version-1 JSON conformance fixture.
- Test Content-Length framing, strict JSON, duplicate-key rejection, frame and header bounds, in-flight and callback-depth limits, cancellation, and shutdown.
- Run Python tests, type checking, lint, formatting, TypeScript tests, type checking, lint, build, document rendering, npm audit, and staged-snapshot verification.
- Probe Workflow without selecting, routing, or modifying its work.

#### Acceptance

- The bridge permits only bridge.initialize, taskContext.resolve, taskContext.compose, bridge.cancel, and bridge.shutdown.
- The Python and TypeScript implementations consume the same shared fixture.
- The Bootstrap task-context pointer verifies after commit and push.
- The Bootstrap repository is clean and synchronized with origin/master.

#### Non-goals

- Treating a successful Workflow inventory as implementation authorization.
- Hiding transitive audit findings or weakening pinned Pi 1.8.0 compatibility.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `establish-task-context-bridge` | `collect-neutral-evidence` | Provides bounded neutral evidence without embedding task semantics in the Git integration. |
| `establish-task-context-bridge` | `compose-pure-task-context` | Provides pure validation, selection, and canonical pointer composition. |
| `establish-task-context-bridge` | `validate-bridge-and-scale` | Proves cross-language conformance, repository correctness, and linked-worktree scaling. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `collect-neutral-evidence` | Bounded neutral Git, task-file, and live-session evidence. | `compose-pure-task-context` | Bounded neutral Git, task-file, and live-session evidence. | Pure composition operates only on supplied evidence from the TypeScript boundary. |
| `collect-neutral-evidence` | Bounded neutral Git, task-file, and live-session evidence. | `validate-bridge-and-scale` | Bounded neutral Git, task-file, and live-session evidence. | Scaling and cancellation tests exercise the real evidence collector. |
| `compose-pure-task-context` | A pure canonical task registry and exact task-context pointer. | `validate-bridge-and-scale` | A pure canonical task registry and exact task-context pointer. | End-to-end verification requires the Python composition result returned through the TypeScript peer. |
