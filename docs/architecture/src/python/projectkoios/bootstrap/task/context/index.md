<!-- Generated from specs/json/architecture/src/python/projectkoios/bootstrap/task/context/index.json. -->

# Task-context bridge

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/python/projectkoios/bootstrap/task/context/index.json`](../../../../../../../../specs/json/architecture/src/python/projectkoios/bootstrap/task/context/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/python/projectkoios/bootstrap/task/context/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.task-context-bridge`
- Architecture version: `0.1.1`
- Status: **Accepted**
- Source SHA-256: `8546e7a89c1c62a070f076e91d1eaeaf6b77f03eafe4e9cdf45055afda3fe1bc`

## Current responsibility

The task-context boundary derives one exact read-only pointer from linked Git worktrees, Markdown task records, and the live pi-intercom roster. The TypeScript peer collects neutral evidence and initiates Python composition during one lifecycle-bound bridge connection. The Python task-context library validates supplied evidence, selects the exact worktree, task, owner, artifact-root disposition, and session, and emits canonical content-addressed records.

The boundary creates no task database, work queue, checkpoint store, generated handoff store, session registry, transcript store, workflow engine, daemon, or browser-accessible process API. Durable task authority remains in reviewed repository records; live session state remains in Pi.

## Full-duplex transport

Python starts one TypeScript child and exchanges JSON-RPC 2.0 messages with Content-Length framing over bounded stdio. Protocol version 1 negotiates named capabilities and permits only bridge.initialize, taskContext.resolve, taskContext.compose, bridge.cancel, and bridge.shutdown. Python requests resolution; TypeScript collects evidence and calls taskContext.compose back into Python before returning the exact composition response. Arbitrary Python or TypeScript method invocation is not supported.

- Frames are bounded at 64 MiB and headers at 8 KiB.
- Concurrent requests are bounded at 16 and callback depth at 8.
- Requests have explicit timeouts and cancellation propagates to active Git and pi-intercom processes.
- Malformed JSON, duplicate object keys, invalid message shapes, unknown response identities, premature exit, and altered composition responses fail closed.
- Shutdown is graceful when possible and otherwise terminates the lifecycle-bound child.

## TypeScript evidence collection

The TypeScript root pins @projectkoios/pi-git to commit 583e2687f74f7b0abe5ba37733208623cd1602fd. The peer uses that read-only generic integration for exact repository-root validation, NUL-delimited worktree evidence, and neutral tracked, untracked, and HEAD inventory beneath the literal docs/tasks prefix. The Git executor strips inherited GIT_* control variables before applying its deterministic read-only environment, preventing caller environment from redirecting repository discovery, trace output, or pathspec interpretation. Project Koios task selection and owner meaning do not enter the Git package.

Task files must be regular non-symlink files and are read with bounded no-follow handles. Collection independently limits one file to 4 MiB, physical task-file reads to 32 MiB, distinct task content to 4 MiB, and emitted task files to 10,000. Identical content is counted once toward the distinct-content bound while every worktree and path retains its own branch, HEAD, tracking, and dirty-content evidence.

The peer invokes pi-intercom list --json with an explicit timeout and bounded stdout and stderr. Git and pi-intercom execution use argv boundaries, deterministic locale, disabled prompts and pagers where applicable, explicit cancellation, and no shell command construction. Git execution additionally removes inherited GIT_* control variables before applying the reviewed safe values. Credentials, authentication paths, bridge invocation, and session paths remain server-side.

## Pure Python composition

projectkoios.bootstrap.harness.task.context contains only supplied-evidence validation, deterministic ordering, exact selection, verification checks, and pointer composition. It performs no CLI parsing, stdout or stderr handling, Git execution, filesystem traversal, or pi-intercom invocation. Requests, evidence, and output use BaseTypedRecord and the shared Project Koios canonical serialization foundation.

- Worktree paths are unique, absolute, registered, and internally consistent with task branch and HEAD evidence.
- Task paths are canonical Markdown paths beneath docs/tasks and carry a valid SHA-256 digest.
- Verified selection requires an existing registered worktree, a tracked task in that worktree, exact owner identity, one matching live session whose cwd is an existing registered worktree, and an explicit external artifact root or no-artifact declaration.
- Canonical task-registry and task-context SHA-256 identities are derived through Project Koios typed-record serialization.
- The process adapter returns exit code 3 for an explicitly required but unverified context and exit code 2 for bridge or evidence failures.

## Process and configuration boundary

projectkoios.bootstrap.cli.adapter owns argument parsing, strict path resolution, bridge command selection, child lifecycle, stdout and stderr, and exit status. scripts/task-context and the projectkoios-task-context entry point are thin adapters. From a repository checkout the command resolves the tracked TypeScript peer and local tsx executable. A separately installed Python package may use PROJECTKOIOS_TASK_CONTEXT_BRIDGE to name one absolute compatible executable; PROJECTKOIOS_INTERCOM_EXECUTABLE may name one absolute pi-intercom executable. Relative paths and shell command strings are rejected.

## Source and test mapping

- `python/src/projectkoios/bootstrap/bridge/stdio.py`
- `python/src/projectkoios/bootstrap/cli/adapter.py`
- `python/src/projectkoios/bootstrap/harness/task/context.py`
- `typescript/src/projectkoios/bootstrap/bridge/protocol.ts`
- `typescript/src/projectkoios/bootstrap/bridge/task-context-evidence.ts`
- `typescript/src/projectkoios/bootstrap/bridge/task-context-peer.ts`
- `specs/json/bridge/task-context-v1.json`
- `python/tests/projectkoios/bootstrap/bridge/`
- `python/tests/projectkoios/bootstrap/cli/`
- `python/tests/projectkoios/bootstrap/harness/task/`
- `typescript/tests/projectkoios/bootstrap/bridge/`
