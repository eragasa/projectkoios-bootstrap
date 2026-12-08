<!-- Generated from specs/json/architecture/src/typescript/projectkoios/control/console/index.json. -->

# TypeScript control console

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/typescript/projectkoios/control/console/index.json`](../../../../../../../specs/json/architecture/src/typescript/projectkoios/control/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/typescript/projectkoios/control/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.typescript.control-console`
- Architecture version: `0.9.0`
- Status: **Draft**
- Source SHA-256: `335132e3ba6f3f965dfcd53ef5ff4ab6685bee9fd210aabc762dc0fd557d2b6a`

## Current responsibility

The TypeScript control-console surface consists of the React browser client and one lifecycle-bound framed Pi SDK peer started by Python. The peer owns only Pi SDK AgentSession and SessionManager handles, disposable OpenUI generation, ordered Pi events, and narrow proxy-tool definitions whose effects execute through Python callbacks. Task discovery, task detail, graph analysis, edits, rendering, Git review, collaboration evidence, HTTP serving, static serving, filesystem access, and repository mutation are Python responsibilities.

The console does not own task authority, a second session or transcript store, provider credentials, workflow state, human presence, or execution authorization. Pi SessionManager remains authoritative for browser-session JSONL and the active branch. Authoritative task JSON remains beneath specs/json/tasks and generated Markdown remains review output beneath docs/tasks.

## Configuration

typescript/apps/control/console/control-console.config.json remains Python-owned Bootstrap application configuration. Frozen Python DataObjectModel dataclasses own its nested application, path-policy, filesystem, content, mutation, Git-evidence, result, Pi-session, and OpenUI constraints and generate deterministic Draft 2020-12 artifacts. This is an instance-customization boundary; generic cross-repository reuse remains a future separately owned projectkoios.console extraction. The peer reads no application configuration file: Python transfers one exact versioned peer record, while TypeScript loads the tracked Python-generated peer schema and converts it through Zod fromJSONSchema before mapping the validated snake-case wire record into Pi SDK settings and proxy definitions. The TypeScript root retains the exact @projectkoios/pi-git pin required by the separate task-context bridge, but no longer depends on @projectkoios/tasks because all canonical Task semantics are consumed by Python.

- The server host is the literal IPv4 loopback address 127.0.0.1.
- The peer revalidates only its Python-supplied canonical cwd, Pi agent directory, and Pi-native worktree session directory. Task, Git, shared-space, and document-family paths are not peer configuration.
- The opaque workspace identity remains in Python and browser projections. The FastAPI process verifies the exact resolved workspace before listening, then transfers a separate strict peer projection containing only canonical cwd, Pi agent directory, and Pi-native worktree session directory; browser requests cannot select or override them.
- Document count and byte limits bound task loading; nested Python-owned repository-tool configuration selects reviewed tools and gives each Python service only its application, path-policy, filesystem, content, mutation, Git-evidence, or result subtree. Strict proxy definitions use maxima from the schema-validated Python record instead of duplicated numeric policy.
- OpenUI response size and retry limits remain application configuration.
- Browser Pi prompt, event, transcript-entry, and session-list limits are explicit application configuration.
- Production starts only through the managed Python FastAPI control plane. Local Vite development is a browser-only client mode and requires an independently started managed FastAPI service for APIs.
- No runtime path installs dependencies or downloads schemas.
- The TypeScript peer has no task-domain package dependency; the separate task-context bridge retains only the reviewed exact @projectkoios/pi-git pin.

## Task transport boundary

React consumes Python-produced projectkoios.control.task-project:2, projectkoios.control.task:2, and explicit task-edit transport records. TypeScript retains transport schemas and browser client functions only; it performs no task discovery, schema validation, source-evidence checking, graph analysis, rendering, filesystem mutation, or Git review.

The editable task contract contains only user-editable development-task fields plus an exact source digest. Repository roots, source paths for mutation, output paths, schemas, document identities, task identities, graph edges, and protected Git operations remain server-controlled.

## Python collaboration transport

React retains the projectkoios.control.collaboration:2 transport contract, but the snapshot is produced entirely by PythonCollaborationApplication. TypeScript performs no Git execution, pi-intercom invocation, cwd matching, session-authority inference, or collaboration policy.

## Browser and dependency graph

The React application provides deterministic Overview, All Tasks, Dependencies, Collaborators, Active Work, Pi Session, Reviews and Handoffs, and Coordination Risks views. Task selection, graph navigation, prompt drafts, and live stream rendering are browser presentation state only. The task inspector renders exact structured fields from the selected authoritative task node.

DependencyGraphView uses @xyflow/react for read-only graph interaction and Dagre for deterministic directed layout. Every edge comes from an authoritative Project Koios dependency assertion. The graph exposes downstream impact but does not claim readiness, completion, schedule, duration, milestones, deadlines, or critical path.

## Browser audit boundary

The tracked Playwright harness builds the production application, starts the real Python FastAPI control plane with its Python task-management and collaboration services plus the real TypeScript child for lifecycle and initialization coverage, launches real Chrome, and exercises deterministic views, task selection, dependency rendering, collaboration evidence, adaptive preview, browser Pi-session create, resume, prompt, refresh recovery, abort, HTTP, and SSE contracts, responsive containment, keyboard reachability, and cross-origin mutation rejection. A deterministic browser-audit peer wraps that child for startup and shutdown while supplying in-memory Pi-session and OpenUI behavior, so repeatable validation contacts no model provider and writes no Pi session.

Browser profiles, traces, screenshots, logs, and test results are disposable operating-system temporary artifacts rather than repository state. The durable harness and audit procedure remain tracked. A passing automated run is browser-execution evidence, not visual acceptance, release authority, deployment authority, or a substitute for a visible production smoke audit when platform or real Pi SDK behavior changes.

## Pi and OpenUI boundary

The adaptive preview requires explicit operator actions, creates a disposable no-tool Pi SDK session, and sends only the selected typed task snapshot. The separate browser-session controller owns at most one active AgentSession, creates or resumes only same-cwd Pi-native sessions marked Project Koios control console, and accepts opaque session IDs rather than paths. New repository-agent sessions enable only the reviewed proxy tools explicitly named by Python. The supported proxy definitions consist of opaque workspace identity, bounded text read, literal search, digest-guarded exact edit, digest-guarded create or replace, Git status, and explicit-path Git diff; repository configuration may select a subset but cannot add a definition. Every definition is sequential and builds its strict path, query, read, search, and diff bounds from Python-supplied configuration before forwarding full-duplex callbacks. TypeScript receives no filesystem, Git, shell, environment, network, commit, push, or authorization authority. Provider credentials, authentication paths, Pi session-file paths, and callback implementation details remain server-side.

The server projects the active Pi branch into bounded user, assistant, tool-result, visible custom, compaction-summary, and branch-summary records while omitting system messages, provider thinking, and image bytes. It streams ordered text, transcript, tool, queue, retry, and settled events, rejects implicit concurrent prompt policy, supports explicit abort, and disposes the active handle on shutdown. Expected and unexpected failure transport uses bounded path-free messages while detailed errors remain server-side. Pi JSONL remains the only durable transcript and session store.

The restricted OpenUI library may render the controlled dependency graph component. The browser session offers sandboxed rendering only when an existing assistant response already contains an OpenUI root program; it does not make a second model call. Malformed output remains contained and leaves deterministic transcript and task views available.

## Source and test mapping

- `typescript/.npmrc`
- `typescript/package.json`
- `typescript/package-lock.json`
- `typescript/src/projectkoios/control/console/contracts/`
- `typescript/src/projectkoios/control/console/contracts/workspace.ts`
- `typescript/src/projectkoios/control/console/pi/browser-session.ts`
- `typescript/src/projectkoios/control/console/pi/tool-proxy.ts`
- `typescript/src/projectkoios/control/console/openui/`
- `python/src/projectkoios/bootstrap/console/app.py`
- `python/src/projectkoios/bootstrap/console/collaboration.py`
- `python/src/projectkoios/bootstrap/console/peer.py`
- `python/src/projectkoios/bootstrap/console/config.py`
- `python/src/projectkoios/bootstrap/console/repository_tools/`
- `specs/json/data-objects/bootstrap/control-console-peer-configuration/schema/v1/schema.json`
- `python/src/projectkoios/bootstrap/console/task_management.py`
- `python/tests/projectkoios/bootstrap/console/browser_audit_server.py`
- `typescript/apps/control/console/src/server/config.ts`
- `typescript/apps/control/console/src/server/pi-peer.ts`
- `typescript/apps/control/console/src/server/`
- `typescript/apps/control/console/src/web/`
- `typescript/playwright.config.ts`
- `typescript/tests/projectkoios/control/console/`
- `typescript/apps/control/console/tests/`
- `docs/developer/control-console-browser-audit.md`
