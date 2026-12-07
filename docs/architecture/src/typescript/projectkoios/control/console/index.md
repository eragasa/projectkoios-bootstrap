<!-- Generated from specs/json/architecture/src/typescript/projectkoios/control/console/index.json. -->

# TypeScript control console

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/typescript/projectkoios/control/console/index.json`](../../../../../../../specs/json/architecture/src/typescript/projectkoios/control/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/typescript/projectkoios/control/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.typescript.control-console`
- Architecture version: `0.4.0`
- Status: **Accepted**
- Source SHA-256: `1768dc209c9b738734fd86aaf361d89d9f51e56bc091cbf986e42c66ebf281ab`

## Current responsibility

The TypeScript control-console surface now consists of the React browser client and one lifecycle-bound framed Pi SDK peer started by Python. The peer temporarily retains the validated read-only task and collaboration projections while their separately tracked Python migration remains pending; it also owns Pi SDK AgentSession and SessionManager handles plus disposable OpenUI generation. The Fastify server remains an explicitly unvalidated local-development and legacy route-test composition only and is not in the production path.

The console does not own task authority, a second session or transcript store, provider credentials, workflow state, human presence, or execution authorization. Pi SessionManager remains authoritative for browser-session JSONL and the active branch. Authoritative task JSON remains beneath specs/json/tasks and generated Markdown remains review output beneath docs/tasks.

## Configuration

typescript/apps/control/console/control-console.config.json owns application runtime settings, one opaque repository-workspace identifier and display label, and the pointer to the single repository document-family configuration. specs/json/document-families/configuration.json owns Architecture and Tasks source roots, output roots, document types, and local schema paths. The TypeScript root pins @projectkoios/tasks and @projectkoios/pi-git to reviewed exact commits and sets allow-git=root so npm may fetch only root-declared Git dependencies.

- The server host is the literal IPv4 loopback address 127.0.0.1.
- Configured repository identity and worktree roots use the canonical Project Koios Repository and RepositoryWorktree values exported by @projectkoios/tasks/repository/base; the console owns only runtime Git evidence.
- The opaque workspace identity is path-free. The Python FastAPI process verifies the exact resolved workspace before listening and transfers it over framed stdio to the peer, which verifies the canonical repository, task-document, shared, Pi agent, and Pi-native worktree session scopes; browser requests cannot select or override them.
- Document count and byte limits bound task loading.
- OpenUI response size and retry limits remain application configuration.
- Browser Pi prompt, event, transcript-entry, and session-list limits are explicit application configuration.
- Production starts only through the managed Python FastAPI control plane. Only the explicitly named local Fastify development mode may start without the managed Python payload.
- No runtime path installs dependencies or downloads schemas.
- The pinned task-domain package contains committed deterministic JavaScript and declarations and requires no dependency lifecycle build script.

## Task transport mapping

TaskRepository reads the exact Python-validated document-family path, verifies that the configured Tasks source, output, and schema paths match the transferred workspace scope, discovers bounded contained task sources, and delegates strict JSON, schema, semantic graph, source-material byte-count, SHA-256, and containment validation to the pinned @projectkoios/tasks TasksDocumentValidator.

After owner validation, the repository maps document-scoped task identities, document summaries, decomposition assertions, and direct output-to-input dependency assertions into console transport records. It retains configured document count and byte limits plus application-specific qualified identifiers and dependency analysis; it does not reimplement owner task invariants. Array order is not treated as priority or execution order.

## Collaboration evidence

CollaborationRepository reads the current Git branch, HEAD, and dirty signal through direct argv-only Git child processes with explicit timeout and output bounds. The process boundary applies deterministic safe environment values and removes inherited GIT_* control variables so caller state cannot redirect repository discovery, pathspec interpretation, or trace output. The repository optionally invokes the public pi-intercom list --json CLI with a strict timeout and bounded output, filters the observer process, and retains only sessions whose canonical cwd exactly matches the configured repository root. Matching is server-side: browser transport receives the opaque workspace identity rather than the absolute session cwd, and unavailable evidence returns a path-free bounded reason.

Human authority and Pi sessions remain different typed records. Human presence is explicitly not inferred. Session names may expose an explicit task label, but presence does not establish task ownership, delivery, response, completion, or mutation authority. Unavailable pi-intercom evidence is a visible bounded state rather than a dashboard failure.

## Browser and dependency graph

The React application provides deterministic Overview, All Tasks, Dependencies, Collaborators, Active Work, Pi Session, Reviews and Handoffs, and Coordination Risks views. Task selection, graph navigation, prompt drafts, and live stream rendering are browser presentation state only. The task inspector renders exact structured fields from the selected authoritative task node.

DependencyGraphView uses @xyflow/react for read-only graph interaction and Dagre for deterministic directed layout. Every edge comes from an authoritative Project Koios dependency assertion. The graph exposes downstream impact but does not claim readiness, completion, schedule, duration, milestones, deadlines, or critical path.

## Browser audit boundary

The tracked Playwright harness builds the production application, starts the real Python FastAPI control plane with a deterministic browser-audit peer, launches real Chrome, and exercises deterministic views, task selection, dependency rendering, collaboration evidence, adaptive preview, browser Pi-session create, resume, prompt, refresh recovery, abort, HTTP, and SSE contracts, responsive containment, keyboard reachability, and cross-origin mutation rejection. The browser-audit peer delegates real read projections through framed stdio but supplies deterministic in-memory Pi-session and OpenUI behavior so repeatable validation contacts no model provider and writes no Pi session.

Browser profiles, traces, screenshots, logs, and test results are disposable operating-system temporary artifacts rather than repository state. The durable harness and audit procedure remain tracked. A passing automated run is browser-execution evidence, not visual acceptance, release authority, deployment authority, or a substitute for a visible production smoke audit when platform or real Pi SDK behavior changes.

## Pi and OpenUI boundary

The adaptive preview requires explicit operator actions, creates a disposable no-tool Pi SDK session, and sends only the selected typed task snapshot. The separate browser-session controller owns at most one active AgentSession, creates or resumes only same-cwd Pi-native sessions marked Project Koios control console, accepts opaque session IDs rather than paths, and uses an empty tool allowlist for new sessions. The framed peer receives the Python-validated canonical cwd, explicit Pi agent directory, and Pi-native encoded worktree session directory during initialization; provider credentials, authentication paths, Pi session-file paths, peer commands, and tool execution remain server-side.

The server projects the active Pi branch into bounded user, assistant, tool-result, visible custom, compaction-summary, and branch-summary records while omitting system messages, provider thinking, and image bytes. It streams ordered text, transcript, tool, queue, retry, and settled events, rejects implicit concurrent prompt policy, supports explicit abort, and disposes the active handle on shutdown. Expected and unexpected failure transport uses bounded path-free messages while detailed errors remain server-side. Pi JSONL remains the only durable transcript and session store.

The restricted OpenUI library may render the controlled dependency graph component. The browser session offers sandboxed rendering only when an existing assistant response already contains an OpenUI root program; it does not make a second model call. Malformed output remains contained and leaves deterministic transcript and task views available.

## Source and test mapping

- `typescript/.npmrc`
- `typescript/package.json`
- `typescript/package-lock.json`
- `typescript/src/projectkoios/control/console/contracts/`
- `typescript/src/projectkoios/control/console/contracts/workspace.ts`
- `typescript/src/projectkoios/control/console/tasks/repository.ts`
- `typescript/src/projectkoios/control/console/tasks/dependencies.ts`
- `typescript/src/projectkoios/control/console/collaboration/repository.ts`
- `typescript/src/projectkoios/control/console/pi/browser-session.ts`
- `typescript/src/projectkoios/control/console/openui/`
- `python/src/projectkoios/bootstrap/console/app.py`
- `python/src/projectkoios/bootstrap/console/peer.py`
- `python/tests/projectkoios/bootstrap/console/browser_audit_server.py`
- `typescript/apps/control/console/src/server/pi-peer.ts`
- `typescript/apps/control/console/src/server/`
- `typescript/apps/control/console/src/web/`
- `typescript/playwright.config.ts`
- `typescript/tests/projectkoios/control/console/`
- `typescript/apps/control/console/tests/`
- `docs/developer/control-console-browser-audit.md`
