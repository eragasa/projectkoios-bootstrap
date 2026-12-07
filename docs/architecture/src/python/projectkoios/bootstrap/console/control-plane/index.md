<!-- Generated from specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json. -->

# Python FastAPI control plane

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json`](../../../../../../../../specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.python.console.control-plane`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `9fb94624c6c92b4ac3e068edab2ffefddbb8859b067713706ea24497e1a93189`

## Current responsibility

projectkoios.bootstrap.console is the production application-server authority for the local control console. ControlConsoleRuntime builds tracked assets and starts one managed Python process; server composes the immutable RepositoryWorkspaceContext, strict runtime configuration, FastAPI application, Uvicorn listener, and one lifecycle-bound TypeScript Pi SDK peer. Production has no Node or TypeScript HTTP listener.

The server now composes the PythonTaskManagementApplication for validated task catalog, detail, graph, edit, render, Git status, and diff behavior. The TypeScript peer supplies only the still-transitional collaboration projection plus OpenUI and Pi SDK operations. Authoritative Tasks JSON and generated Markdown remain ordinary Git files, canonical validation and rendering remain mothership-owned, and Pi SessionManager JSONL remains the only durable conversation store.

## HTTP and static boundary

- The production listener binds only literal IPv4 loopback through pinned FastAPI and Uvicorn dependencies.
- Python serves the built React entrypoints and assets, owns all browser JSON and SSE routes, and preserves the static cross-origin header required by sandboxed module rendering.
- Mutation middleware checks the bounded same-origin allowlist, request byte limit, and body-receipt deadline before route execution or peer mutation.
- Mutation JSON rejects duplicate keys, nonstandard numbers, non-object bodies, unsupported fields, stale task-source digests, invalid editable task fields, empty prompts, and configured request or prompt-size violations.
- Unexpected HTTP and SSE failures are logged server-side and projected as bounded path-free public messages.
- Repository, task, Git, Pi, shared-space, peer-command, credential, and tool paths are never accepted from browser requests.

## Peer lifecycle and streams

TypeScriptControlConsolePeer starts the compiled pi-peer module as a direct child over the existing bounded Content-Length framed JSON-RPC transport. Python negotiates an explicit capability set, transfers the exact revalidated private workspace scope and reviewed limits, serializes commands through one bounded request lock, and disposes the child during FastAPI shutdown. The peer accepts no browser socket, root selector, arbitrary method name, shell command, or durable application state.

OpenUI and Pi prompt operations use opaque in-memory operation identifiers and an explicit active-operation limit. The peer acknowledges a start request, sends ordered bounded event notifications, and emits one completion or error notification. Python converts those notifications to SSE, applies a configured stream deadline, sends explicit cancellation on browser disconnect, and keeps abort available while a prompt stream is active. Bridge notifications are dispatched even when no outbound request is waiting.

## Managed process boundary

ControlConsoleRuntime revalidates the workspace immediately before startup, runs the deterministic TypeScript build, and starts projectkoios.bootstrap.console.server with a token and exact validated payload. The child independently reloads configuration, compares the exact workspace mapping, requires the compiled peer and built React assets, then starts Uvicorn. Stop verifies the token against the direct Python process, allows bounded Uvicorn and FastAPI lifespan cleanup to close the Pi peer, then force-terminates only the reverified isolated process group if graceful shutdown exceeds its deadline. Runtime identity and logs remain disposable operating-system temporary artifacts.

## Source and test mapping

- `python/pyproject.toml`
- `python/src/projectkoios/bootstrap/bridge/stdio.py`
- `python/src/projectkoios/bootstrap/console/app.py`
- `python/src/projectkoios/bootstrap/console/config.py`
- `python/src/projectkoios/bootstrap/console/peer.py`
- `python/src/projectkoios/bootstrap/console/runtime.py`
- `python/src/projectkoios/bootstrap/console/task_management.py`
- `python/src/projectkoios/bootstrap/console/server.py`
- `python/src/projectkoios/bootstrap/console/workspace.py`
- `python/tests/projectkoios/bootstrap/bridge/test_stdio.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleApp.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsolePeer.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleRuntime.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleServer.py`
- `python/tests/projectkoios/bootstrap/console/test__TaskManagementApplication.py`
- `python/tests/projectkoios/bootstrap/console/browser_audit_server.py`
- `typescript/apps/control/console/src/server/pi-peer.ts`
- `typescript/apps/control/console/tests/e2e/console.spec.ts`
- `typescript/playwright.config.ts`
