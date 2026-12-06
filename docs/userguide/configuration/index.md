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
| Control-console package | `typescript/apps/control/console/package.json` | App dependencies and development, build, test, and start commands. |
| Control-console compiler | `typescript/apps/control/console/tsconfig.*.json` | Server, browser, and app-test compilation boundaries. |
| Control-console browser build | `typescript/apps/control/console/vite.config.ts` | Browser entrypoints, development proxy, and production asset output. |
| Control-console app tests | `typescript/apps/control/console/vitest.config.ts` | Fastify and browser-composition tests owned by the app. |
| Control-console runtime | `typescript/apps/control/console/control-console.config.json` | Repository root, loopback endpoints, parser limits, and Pi/OpenUI limits. |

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

`python/pyproject.toml` pins the shared Project Koios repository and
serialization foundations to immutable commit
`18b3ead9c3bc77f3bd60e29bb1a492c980e5a1e2`. Installation fetches that exact
revision and its declared dependencies; Bootstrap does not copy those generic
modules.

Every repository command delegates to `scripts/lib/run-python-module`. The
launcher adds `python/src` to `PYTHONPATH` and executes
`PROJECTKOIOS_BOOTSTRAP_PYTHON` when supplied; otherwise it uses
`python/.venv/bin/python3.14`. It never installs or downloads packages. A
missing executable or missing pinned repository or serialization dependency
produces a bounded setup error without a traceback.

`task-context` additionally requires the reviewed TypeScript dependencies under
`typescript/node_modules`. From a repository checkout it resolves the local
`tsx` executable and the tracked task-context bridge peer automatically. A
separately installed Python package may set
`PROJECTKOIOS_TASK_CONTEXT_BRIDGE` to one absolute executable implementing the
same version-1 framed bridge; relative paths and shell command strings are
rejected. `PROJECTKOIOS_INTERCOM_EXECUTABLE` may similarly identify an absolute
pi-intercom executable for the TypeScript peer. Neither setting may be supplied
by a browser request.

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
TypeScript package. The root package pins `@projectkoios/tasks` to the exact Project Koios commit
above and `@projectkoios/pi-git` to
`362fc89914f42c98421112d01a27083a4e6eca03`. Dependency installation is run
with lifecycle scripts disabled for the Git integration. The task-context
bridge uses its bounded read-only Git execution and neutral inventory evidence;
Project Koios task selection remains in Python. The tasks dependency ships
committed deterministic JavaScript and declarations and runs no dependency
lifecycle build script. The console consumes canonical repository and worktree
identity values through the explicit `@projectkoios/tasks/repository/base`
export; it does not define a second repository identity model.

## Control console

The reviewed runtime file is
`typescript/apps/control/console/control-console.config.json`:

```json
{
  "repositoryRoot": "../../../..",
  "server": {
    "host": "127.0.0.1",
    "port": 4320
  },
  "web": {
    "developmentPort": 5174,
    "buildDirectory": "dist/web"
  },
  "documents": {
    "configurationPath": "specs/json/document-families/configuration.json",
    "maxDocumentBytes": 262144,
    "maxDocuments": 512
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

- `repositoryRoot` bounds every task-document read.
- `server.host` is schema-restricted to `127.0.0.1`; remote binding is invalid.
- `server.port` is the production and API port.
- `web.developmentPort` is Vite's foreground development port.
- `web.buildDirectory` is the app-relative production asset directory.
- `documents.configurationPath` selects the repository-relative Project Koios
  document-family configuration.
- `documents.maxDocumentBytes` limits each authoritative task JSON document
  before reading.
- `documents.maxDocuments` limits the configured task-document catalog.
- `openui.maxResponseCharacters` bounds accumulated generated OpenUI text.
- `openui.maxRetries` controls the Pi SDK retry setting for one disposable
  generation session.
- `piSession.maxPromptCharacters` bounds one submitted browser-session prompt.
- `piSession.maxEventCharacters` bounds projected message, tool, and retry
  payloads.
- `piSession.maxTranscriptEntries` bounds the active-branch transcript returned
  to the browser.
- `piSession.maxSessions` bounds the browser-owned Pi-native session list.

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

Start development from the app root:

```bash
cd typescript/apps/control/console
npm run dev
```

Build at the TypeScript root, then start the foreground production server from
the app root:

```bash
cd typescript
npm run build
cd apps/control/console
npm start
```

The server also accepts an explicit runtime configuration path:

```bash
npm start -- --config /absolute/path/to/control-console.config.json
```

A replacement configuration must pass the same schema. It cannot enable remote
binding, browser credentials, filesystem tools, a second session or transcript
store, or additional OpenUI components. Browser-owned conversations use Pi's
native session JSONL persistence and are resumed by opaque session ID; session
paths never enter browser contracts.
