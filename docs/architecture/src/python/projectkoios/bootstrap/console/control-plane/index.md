<!-- Generated from specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json. -->

# Python FastAPI control plane

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json`](../../../../../../../../specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.python.console.control-plane`
- Architecture version: `0.4.0`
- Status: **Draft**
- Source SHA-256: `cb95e8c7d8e61251f0eb742883f18fb34563a5f840d56774b334ab326ce02a8e`

## Current responsibility

projectkoios.bootstrap.console is the production application-server authority for the local control console. ControlConsoleRuntime builds tracked assets and starts one managed Python process; server composes the immutable RepositoryWorkspaceContext, strict runtime configuration, FastAPI application, Uvicorn listener, and one lifecycle-bound TypeScript Pi SDK peer. Production has no Node or TypeScript HTTP listener.

The server composes PythonTaskManagementApplication for validated task catalog, detail, graph, edit, render, Git status, and diff behavior; PythonCollaborationApplication for repository and live-session evidence; and RepositoryPiToolApplication for bounded repository read, literal search, digest-guarded exact edit and write, Git status, and explicit-path Git diff callback effects. The TypeScript peer owns only Pi SDK AgentSession and SessionManager handles, disposable OpenUI generation, ordered Pi events, and narrow proxy-tool definitions. Authoritative Tasks JSON and generated Markdown remain ordinary Git files, canonical validation and rendering remain mothership-owned, and Pi SessionManager JSONL remains the only durable conversation store.

## HTTP and static boundary

- The production listener binds only literal IPv4 loopback through pinned FastAPI and Uvicorn dependencies.
- Python serves the built React entrypoints and assets, owns all browser JSON and SSE routes, and preserves the static cross-origin header required by sandboxed module rendering.
- Mutation middleware checks the bounded same-origin allowlist, request byte limit, and body-receipt deadline before route execution or peer mutation.
- Mutation JSON rejects duplicate keys, nonstandard numbers, non-object bodies, unsupported fields, stale task-source digests, invalid editable task fields, empty prompts, and configured request or prompt-size violations.
- Unexpected HTTP and SSE failures are logged server-side and projected as bounded path-free public messages.
- Repository, task, Git, Pi, shared-space, peer-command, credential, and tool paths are never accepted from browser requests.

## Peer lifecycle and streams

TypeScriptControlConsolePeer starts the compiled pi-peer module as a direct child over the bounded Content-Length framed JSON-RPC transport. Python negotiates an explicit capability set, transfers the exact revalidated private Pi workspace scope, reviewed limits, enabled proxy-tool names, and callback timeout, serializes commands through one bounded request lock, and disposes the child during FastAPI shutdown. The peer reads no application configuration file and accepts no browser socket, root selector, arbitrary method name, command, credential payload, or durable application state.

OpenUI and Pi prompt operations use opaque in-memory operation identifiers and an explicit active-operation limit. The peer acknowledges a start request, sends ordered bounded event notifications, and emits one completion or error notification. Python converts those notifications to SSE, applies a configured stream deadline, sends explicit cancellation on browser disconnect, and keeps abort available while a prompt stream is active. Pi proxy-tool calls use the same full-duplex channel to invoke only Python-enabled callback methods; inbound callback work is bounded and cancellable without blocking the reader. Each handler owns its irreversible commit point so cancellation cannot convert a completed filesystem effect into a false cancelled response.

## Repository tool boundary

RepositoryPiToolApplication derives every operation from the immutable canonical worktree and accepts only bounded repository-relative POSIX paths. Descriptor-relative no-follow traversal admits regular files and existing directories only, rechecks directory and file identity around reads and writes, rejects credentials and .git, and atomically creates or replaces same-directory files. Replacements require the exact current SHA-256 digest; exact edits also require one unique source match. Generic tools cannot write authoritative Tasks, architecture, document-family configuration, control-console configuration, generated Tasks or architecture Markdown, or AGENTS.md records.

A disposable operating-system flock grants one writable agent per canonical worktree, while an in-process nonblocking lock serializes mutations. Search, file, write, result, line, path, Git output, callback, process, and cancellation limits are explicit. Git status and explicit-path diff use bounded argv with NUL-safe status, disabled external diff and textconv, stripped inherited redirection, editor, pager, configuration, prompt, and trace controls, and no mutation or remote subcommands. Tool edits remain ordinary uncommitted working-tree changes.

## Managed process boundary

ControlConsoleRuntime revalidates the workspace immediately before startup, runs the deterministic TypeScript build, and starts projectkoios.bootstrap.console.server with a token and exact validated payload. The child independently reloads configuration, compares the exact workspace mapping, requires the compiled peer and built React assets, then starts Uvicorn. Stop verifies the token against the direct Python process, allows bounded Uvicorn and FastAPI lifespan cleanup to close the Pi peer, then force-terminates only the reverified isolated process group if graceful shutdown exceeds its deadline. Runtime identity and logs remain disposable operating-system temporary artifacts.

## Source and test mapping

- `python/pyproject.toml`
- `python/src/projectkoios/bootstrap/bridge/stdio.py`
- `python/src/projectkoios/bootstrap/console/app.py`
- `python/src/projectkoios/bootstrap/console/collaboration.py`
- `python/src/projectkoios/bootstrap/console/config.py`
- `python/src/projectkoios/bootstrap/console/peer.py`
- `python/src/projectkoios/bootstrap/console/runtime.py`
- `python/src/projectkoios/bootstrap/console/task_management.py`
- `python/src/projectkoios/bootstrap/console/tools.py`
- `python/src/projectkoios/bootstrap/console/server.py`
- `python/src/projectkoios/bootstrap/console/workspace.py`
- `python/tests/projectkoios/bootstrap/bridge/test_stdio.py`
- `python/tests/projectkoios/bootstrap/console/test__CollaborationApplication.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleApp.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsolePeer.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleRuntime.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleServer.py`
- `python/tests/projectkoios/bootstrap/console/test__TaskManagementApplication.py`
- `python/tests/projectkoios/bootstrap/console/test__PiToolApplication.py`
- `python/tests/projectkoios/bootstrap/console/browser_audit_server.py`
- `typescript/apps/control/console/src/server/pi-peer.ts`
- `typescript/src/projectkoios/control/console/pi/tool-proxy.ts`
- `typescript/apps/control/console/tests/e2e/console.spec.ts`
- `typescript/playwright.config.ts`
