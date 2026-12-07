<!-- Generated from specs/json/architecture/src/python/projectkoios/bootstrap/console/workspace/index.json. -->

# Python repository workspace

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/python/projectkoios/bootstrap/console/workspace/index.json`](../../../../../../../../specs/json/architecture/src/python/projectkoios/bootstrap/console/workspace/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/python/projectkoios/bootstrap/console/workspace/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.python.console.repository-workspace`
- Architecture version: `0.2.1`
- Status: **Draft**
- Source SHA-256: `91feea13b3b94180e67c02cc8f10181dd0207513207633791f6c8637add5f48e`

## Current responsibility

projectkoios.bootstrap.console.workspace resolves one immutable server-owned repository workspace from the reviewed control-console configuration. It combines a path-free opaque identity with one canonical Git worktree, mothership-configured Tasks roots, the official Pi agent and session roots, and the initial Git-backed shared-space scope.

The module owns application composition and containment only. It imports canonical Project Koios document-family and repository values, defines no Task semantics, stores no runtime state, and contains no Workflow definition, marking, effect, retry, replay, completion, tenant, authentication, or authorization behavior.

## Configuration and resolution

- RepositoryWorkspaceConfiguration requires the reviewed config to be a regular JSON file with duplicate object keys rejected.
- The workspace object contains exactly one opaque ws_ identifier and one bounded display label.
- repositoryRoot resolves relative to the configuration file and must be the canonical root of a live Git worktree.
- The document-family configuration is schema-validated through the pinned mothership API; its Tasks source, output, and schema paths must resolve inside the selected worktree.
- PI_CODING_AGENT_DIR follows Pi's supported server-side configuration with current-user tilde expansion; when absent the scope is the user's .pi/agent directory. Relative configured roots and existing non-directory targets are rejected.
- The initial shared-space root is exactly the selected worktree and creates no new storage service or persistence authority.

## Context and resolver

RepositoryWorkspaceContext is a frozen slotted value. Its Git scope is the selected worktree root; its task and shared paths must remain inside that root. public_mapping returns only the workspace transport schema, opaque identifier, and display label. validated_mapping is the explicit private managed-process and peer transfer contract; it remains server-side and is never a browser projection.

RepositoryWorkspaceResolver is a nominal abstract runtime boundary. SingleRepositoryWorkspaceResolver returns the exact configured context and accepts no browser identity, path, principal, or tenant selector. A future authenticated request-scoped resolver may replace it without changing the services that consume RepositoryWorkspaceContext.

## Control-console integration

ControlConsoleRuntime resolves the repository workspace during construction, revalidates it immediately before startup, and transfers the exact immutable identity, canonical worktree, task-document paths, Pi roots, Pi-native worktree session directory, and shared-space root to the managed FastAPI child. The child independently reloads configuration and requires an exact match before listening. It supplies task scope directly to the Python task-management application and transfers only the private workspace values required by the lifecycle-bound TypeScript peer over framed stdio.

The Python task-management application receives the configured source, output, schema, Git, and shared-space scopes directly from RepositoryWorkspaceContext. The TypeScript peer verifies the Python-resolved workspace payload and supplies only its transitional collaboration projection plus OpenUI and Pi session scopes. Collaboration matching may inspect canonical Pi cwd server-side, but browser transport receives only workspace identity. Pi create, list, and resume receive explicit canonical cwd, agent directory, and Pi's native encoded worktree session directory while Pi SessionManager JSONL remains authoritative.

## Source and test mapping

- `python/src/projectkoios/bootstrap/console/workspace.py`
- `python/src/projectkoios/bootstrap/console/runtime.py`
- `python/tests/projectkoios/bootstrap/console/test__RepositoryWorkspace.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleRuntime.py`
- `typescript/apps/control/console/control-console.config.json`
- `typescript/apps/control/console/src/server/config.ts`
- `python/src/projectkoios/bootstrap/console/app.py`
- `python/src/projectkoios/bootstrap/console/config.py`
- `python/src/projectkoios/bootstrap/console/peer.py`
- `python/src/projectkoios/bootstrap/console/server.py`
- `python/src/projectkoios/bootstrap/console/task_management.py`
- `typescript/apps/control/console/src/server/pi-peer.ts`
- `typescript/src/projectkoios/control/console/contracts/workspace.ts`
- `typescript/src/projectkoios/control/console/collaboration/repository.ts`
- `typescript/src/projectkoios/control/console/tasks/repository.ts`
- `typescript/src/projectkoios/control/console/pi/browser-session.ts`
- `typescript/src/projectkoios/control/console/pi/openui-generator.ts`
- `typescript/apps/control/console/src/web/App.tsx`
- `typescript/tests/projectkoios/control/console/collaboration/repository.test.ts`
- `typescript/apps/control/console/tests/server/config.test.ts`
- `typescript/apps/control/console/tests/server/main.test.ts`
- `typescript/apps/control/console/tests/e2e/console.spec.ts`
