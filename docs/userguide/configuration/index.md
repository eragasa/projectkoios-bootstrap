# Configuration

Project Koios Bootstrap uses language-first toolchain roots. Repository-root
files coordinate the repository; language and application settings remain with
the code they configure.

## Configuration ownership

| Scope | Location | Responsibility |
| --- | --- | --- |
| Python library | `python/pyproject.toml` | Package metadata, Python source discovery, Pytest, Ruff, and Mypy settings. |
| Shared TypeScript library | `typescript/package.json` | `@projectkoios/core` package metadata, exports, exact dependencies, scripts, and app workspaces. |
| TypeScript Git dependency policy | `typescript/.npmrc` | Permit only Git dependencies declared by the root TypeScript package. |
| Shared TypeScript compiler | `typescript/tsconfig.base.json` | Compiler rules shared by the library and applications. |
| Shared TypeScript library check | `typescript/tsconfig.json` | Reusable `typescript/src/projectkoios/` source and test checking. |
| Shared TypeScript library build | `typescript/tsconfig.build.json` | Declaration and JavaScript output under `typescript/dist/library/`. |
| Shared TypeScript lint | `typescript/eslint.config.js` | Library and application lint rules. |
| Shared TypeScript tests | `typescript/vitest.config.ts` | Reusable-library tests under `typescript/tests/projectkoios/`. |
| Control-console package | `typescript/apps/control/console/package.json` | React, Pi-peer, Vite, build, and test dependencies and commands. |
| Control-console compiler | `typescript/apps/control/console/tsconfig.*.json` | Server, browser, and app-test compilation boundaries. |
| Control-console browser build | `typescript/apps/control/console/vite.config.ts` | Browser entrypoints, development proxy, and production asset output. |
| Control-console app tests | `typescript/apps/control/console/vitest.config.ts` | Pi integration and browser-composition tests owned by the app. |
| FastAPI control plane | `python/src/projectkoios/bootstrap/console/` | Production HTTP, SSE, static serving, Python task management, process composition, and Pi-peer lifecycle. |
| Control-console runtime | `typescript/apps/control/console/control-console.config.json` | Opaque repository-workspace identity, repository root, loopback endpoints, parser limits, and Pi/OpenUI limits. |

Configuration files contain reviewed defaults only. Credentials, provider
tokens, transcripts, generated previews, and live session state must not be
stored in them.

## Python

Create the canonical repository environment and install the package with its
optional development tools from the repository root:

```bash
python3.14 -m venv python/.venv
python/.venv/bin/python -m pip install -e 'python[dev]'
```

Run the complete Python validation from the repository root:

```bash
python/.venv/bin/python -m pytest -q -c python/pyproject.toml python/tests
python/.venv/bin/python -m ruff check --config python/pyproject.toml \
  python/src python/tests
python/.venv/bin/python -m ruff format --check --config python/pyproject.toml \
  python/src python/tests
python/.venv/bin/python -m mypy --config-file python/pyproject.toml \
  python/src python/tests
```

`python/pyproject.toml` pins FastAPI and Uvicorn for the production control
plane and pins the shared Project Koios repository, serialization foundations,
and canonical Task-family contract to immutable commit
`bdf34889f26b8b71f4855f1f99c9b281361f855e`. Installation fetches that exact
revision and its declared dependencies; Bootstrap consumes the canonical
mothership API through application bindings and does not copy those generic or
Task-domain modules.

Every repository command delegates to `scripts/lib/run-python-module`. The
launcher adds `python/src` to `PYTHONPATH` and executes
`PROJECTKOIOS_BOOTSTRAP_PYTHON` when supplied; otherwise it uses
`python/.venv/bin/python3.14`. It never installs or downloads packages. A
missing executable or missing pinned repository or serialization dependency
produces a bounded setup error without a traceback.

## TypeScript

Install all TypeScript workspace dependencies from the language root:

```bash
cd typescript
npm install
```

Run reusable-library and application validation from that directory:

```bash
npm run typecheck
npm run lint
npm test
npm run build
npm audit --audit-level=high
```

The reusable library lives under `typescript/src/projectkoios/`; app-specific
composition lives under `typescript/apps/`. `typescript/.npmrc` sets
`allow-git=root`, so npm may fetch only Git dependencies declared by the root
TypeScript package. The root package pins `@projectkoios/pi-git` to its reviewed
exact commit for the separate task-context bridge. It no longer depends on
`@projectkoios/tasks`: the Python package alone pins the exact Project Koios
commit above and owns all canonical task validation, graph, rendering, and
repository/worktree identity consumption for the console.

## Control console

The reviewed runtime file is
`typescript/apps/control/console/control-console.config.json`:

```json
{
  "workspace": {
    "id": "ws_10db79a1fac9422da4c192e5d87954a5",
    "label": "Project Koios Bootstrap"
  },
  "repositoryRoot": "../../../..",
  "server": {
    "host": "127.0.0.1",
    "port": 4320,
    "maxRequestBytes": 65536,
    "requestTimeoutSeconds": 30,
    "streamTimeoutSeconds": 600
  },
  "web": {
    "developmentPort": 5174,
    "buildDirectory": "dist/web"
  },
  "documents": {
    "configurationPath": "specs/json/document-families/configuration.json",
    "maxDocumentBytes": 262144,
    "maxDocuments": 512,
    "maxDiffBytes": 262144
  },
  "repositoryTools": {
    "enabledNames": [
      "projectkoios_workspace",
      "projectkoios_read_file",
      "projectkoios_search",
      "projectkoios_edit_file",
      "projectkoios_write_file",
      "projectkoios_git_status",
      "projectkoios_git_diff"
    ],
    "maxPathCharacters": 1024,
    "maxToolCallIdCharacters": 256,
    "maxFileBytes": 1048576,
    "maxWriteBytes": 1048576,
    "maxResultCharacters": 100000,
    "maxSearchFiles": 1000,
    "maxSearchResults": 100,
    "defaultSearchResults": 50,
    "maxQueryCharacters": 256,
    "maxSearchLineCharacters": 500,
    "searchContextCharacters": 100,
    "maxReadLines": 1000,
    "defaultReadLines": 200,
    "maxGitBytes": 262144,
    "maxGitStderrBytes": 65536,
    "maxGitStatusEntries": 2000,
    "maxGitDiffPaths": 16,
    "gitTimeoutSeconds": 5,
    "temporaryFileAttempts": 128,
    "skipDirectories": [".git", ".venv", "node_modules", "dist", "__pycache__"],
    "sensitiveNames": [".env", ".git", ".netrc", ".npmrc", ".pypirc", "credentials", "credentials.json", "id_dsa", "id_ed25519", "id_rsa"],
    "sensitiveNamePrefixes": [".env."],
    "sensitiveSuffixes": [".key", ".p12", ".pem", ".pfx"],
    "protectedBasenames": ["AGENTS.md"],
    "protectedPrefixes": ["docs/architecture", "docs/tasks", "specs/json/architecture", "specs/json/document-families", "specs/json/tasks"],
    "protectedPaths": ["typescript/apps/control/console/control-console.config.json"]
  },
  "openui": {
    "maxResponseCharacters": 100000,
    "maxRetries": 1
  },
  "piSession": {
    "maxPromptCharacters": 20000,
    "maxEventCharacters": 100000,
    "maxTranscriptEntries": 500,
    "maxSessions": 100
  }
}
```

All relative paths resolve from the runtime configuration file.

- `workspace.id` is a stable opaque server-configured identity; it does not encode a path or tenant.
- `workspace.label` is the bounded display name exposed with that identity.
- `repositoryRoot` selects the one canonical Git worktree and bounds every task-document read, Git operation, agent cwd, and initial shared-space scope.
- `server.host` is schema-restricted to `127.0.0.1`; remote binding is invalid.
- `server.port` is the production and API port.
- `server.maxRequestBytes` bounds each browser mutation body before route or peer execution.
- `server.requestTimeoutSeconds` bounds mutation-body receipt and one framed peer command.
- `server.streamTimeoutSeconds` bounds one OpenUI or Pi prompt stream.
- `web.developmentPort` is Vite's foreground development port.
- `web.buildDirectory` is the app-relative production asset directory.
- `documents.configurationPath` selects the repository-relative Project Koios
  document-family configuration.
- `documents.maxDocumentBytes` limits each authoritative task JSON document
  before reading.
- `documents.maxDocuments` limits the configured task-document catalog.
- `documents.maxDiffBytes` bounds task-edit Git diff evidence returned to the browser.
- `repositoryTools.enabledNames` selects a subset of the reviewed proxy-tool
  definitions for this repository; unsupported names fail startup.
- `repositoryTools.maxPathCharacters`, `maxToolCallIdCharacters`,
  `maxFileBytes`, `maxWriteBytes`, and `maxResultCharacters` bound repository
  inputs, files, atomic writes, callback identifiers, and results.
- `repositoryTools.maxSearchFiles`, `maxSearchResults`,
  `defaultSearchResults`, `maxQueryCharacters`, `maxSearchLineCharacters`, and
  `searchContextCharacters` define the repository's literal-search policy.
- `repositoryTools.maxReadLines` and `defaultReadLines` define bounded read
  projections. The TypeScript proxy schemas receive the same configured
  maxima from Python rather than duplicating numeric limits.
- `repositoryTools.maxGitBytes`, `maxGitStderrBytes`,
  `maxGitStatusEntries`, `maxGitDiffPaths`, and `gitTimeoutSeconds` bound the
  read-only Git evidence operations.
- `repositoryTools.temporaryFileAttempts` bounds collision retries for one
  descriptor-relative atomic write.
- `repositoryTools.skipDirectories`, `sensitiveNames`,
  `sensitiveNamePrefixes`, and `sensitiveSuffixes` define repository-specific
  discovery and credential exclusions.
- `repositoryTools.protectedBasenames`, `protectedPrefixes`, and
  `protectedPaths` define repository-specific generic-write exclusions. The
  configured document-family authority file remains protected independently.

Each repository instance owns this reviewed `repositoryTools` section, so it
can select and bound the common console capabilities without forking the
console implementation. Configuration changes cannot invent tools, grant
shell or network authority, or disable descriptor-relative containment, file
identity checks, digest guards, atomic replacement, cancellation commit
points, read-only Git command construction, or the protection of the active
Project Koios document-family configuration. Those are implementation
invariants rather than configuration policy.
- `openui.maxResponseCharacters` bounds accumulated generated OpenUI text.
- `openui.maxRetries` controls the Pi SDK retry setting for one disposable
  generation session.
- `piSession.maxPromptCharacters` bounds one submitted browser-session prompt.
- `piSession.maxEventCharacters` bounds projected message, tool, and retry
  payloads.
- `piSession.maxTranscriptEntries` bounds the active-branch transcript returned
  to the browser.
- `piSession.maxSessions` bounds the browser-owned Pi-native session list.

The Python production preflight resolves and revalidates the repository workspace before starting the managed FastAPI process. That process independently reloads the reviewed configuration, requires an exact workspace match before listening, supplies task, Git, collaboration, and callback scope directly to Python applications, and transfers only the canonical Pi cwd and session scope, Pi/OpenUI limits, enabled proxy-tool names, and callback timeout to the lifecycle-bound TypeScript peer over framed stdio. The peer reads no configuration file. Pi agent and session roots follow Pi's server-side `PI_CODING_AGENT_DIR` configuration, or the standard `~/.pi/agent` default when it is absent. Session create, list, and resume use Pi's existing encoded worktree directory below the agent `sessions` root, so existing Pi-native JSONL is neither moved nor copied. The browser receives only the workspace ID and label; it cannot submit or override repository, task, Git, Pi-session, shared-space, peer-command, or proxy-tool values.

The repository document-family configuration lives at
`specs/json/document-families/configuration.json`. It is the single owner of
Architecture and Tasks source roots, output roots, document types, and local
schema paths. Regenerate or check configured documents with:

```bash
./scripts/render-documents --family Tasks --all --write
./scripts/render-documents --family Architecture --all --write
./scripts/render-documents --family Tasks --all --check
./scripts/render-documents --family Architecture --all --check
```

The wrappers use the existing configured Python environment and never install
or download schemas at runtime.

After installing the Bootstrap Python package, build and start the local
production console with:

```bash
projectkoios-bootstrap console start
```

The command returns after `http://127.0.0.1:4320/api/project` reports the typed
project snapshot. It writes only disposable process identity and a per-run log
under the operating-system temporary directory. Stop the exact token-verified
process with:

```bash
projectkoios-bootstrap console stop
```

Neither command installs dependencies, configures autostart, creates a system
service, or persists task and OpenUI state.

For browser hot reload, start the managed FastAPI service first and then run
Vite from the app root:

```bash
projectkoios-bootstrap console start
cd typescript/apps/control/console
npm run dev
```

Production startup is available only through `projectkoios-bootstrap console
start`. FastAPI is the sole HTTP application server and owns task reads and
edits, static production assets, JSON, SSE, request policy, cancellation,
shutdown, and the lifecycle of the framed TypeScript Pi peer. `npm run dev`
starts only Vite's browser-development server and proxies API requests to the
independently managed FastAPI service; it is not another application server.

The reviewed runtime configuration remains fixed at the repository path shown
above. The task-edit API requires an exact source digest, validates only the
editable fields of an existing task, writes authoritative JSON plus its
deterministic generated Markdown, and returns bounded Git review evidence. It
does not stage, commit, push, accept, prioritize, schedule, dispatch, complete,
release, or publish a task. The configuration cannot enable remote binding, browser credentials, a second
session or transcript store, arbitrary tools, or additional OpenUI components.
Python enables the fixed reviewed proxy set for opaque workspace identity,
bounded text read, literal search, digest-guarded exact edit and create or
replace, Git status, and explicit-path Git diff. These callbacks reject
absolute and traversal paths, symlinks, special files, credentials, `.git`, and
protected authority records; they cannot run shell commands, access the
network, stage, commit, push, fetch, change branches or remotes, or manage
worktrees.
Browser-owned conversations use Pi's native session JSONL persistence and are
resumed by opaque session ID; session paths never enter browser contracts.
