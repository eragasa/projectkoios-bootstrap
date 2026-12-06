<!-- Generated from specs/json/architecture/src/typescript/projectkoios/control/console/index.json. -->

# TypeScript control console

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/typescript/projectkoios/control/console/index.json`](../../../../../../../specs/json/architecture/src/typescript/projectkoios/control/console/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/typescript/projectkoios/control/console/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.typescript.control-console`
- Architecture version: `0.3.1`
- Status: **Accepted**
- Source SHA-256: `aad35cda5082952fabf58d2371567a7bd0598acf9ad3c19c594a5300858195a7`

## Current responsibility

The TypeScript control console is a private Bootstrap candidate that maps configured Project Koios Tasks JSON, explicit dependency edges, bounded Git evidence, and public pi-intercom session evidence into a loopback browser interface. It retains the user-initiated no-tool Pi and sandboxed OpenUI preview and adds one server-owned browser Pi session backed only by Pi-native session persistence.

The console does not own task authority, a second session or transcript store, provider credentials, workflow state, human presence, or execution authorization. Pi SessionManager remains authoritative for browser-session JSONL and the active branch. Authoritative task JSON remains beneath specs/json/tasks and generated Markdown remains review output beneath docs/tasks.

## Configuration

typescript/apps/control/console/control-console.config.json owns application runtime settings and points to the single repository document-family configuration. specs/json/document-families/configuration.json owns Architecture and Tasks source roots, output roots, document types, and local schema paths. The TypeScript root pins @projectkoios/tasks and @projectkoios/pi-git to reviewed exact commits and sets allow-git=root so npm may fetch only root-declared Git dependencies.

- The server host is the literal IPv4 loopback address 127.0.0.1.
- Configured repository identity and worktree roots use the canonical Project Koios Repository and RepositoryWorktree values exported by @projectkoios/tasks/repository/base; the console owns only runtime Git evidence.
- Document count and byte limits bound task loading.
- OpenUI response size and retry limits remain application configuration.
- Browser Pi prompt, event, transcript-entry, and session-list limits are explicit application configuration.
- No runtime path installs dependencies or downloads schemas.
- The pinned task-domain package contains committed deterministic JavaScript and declarations and requires no dependency lifecycle build script.

## Task transport mapping

TaskRepository reads the configured document-family source, discovers bounded contained task sources, and delegates strict JSON, schema, semantic graph, source-material byte-count, SHA-256, and containment validation to the pinned @projectkoios/tasks TasksDocumentValidator.

After owner validation, the repository maps document-scoped task identities, document summaries, decomposition assertions, and direct output-to-input dependency assertions into console transport records. It retains configured document count and byte limits plus application-specific qualified identifiers and dependency analysis; it does not reimplement owner task invariants. Array order is not treated as priority or execution order.

## Collaboration evidence

CollaborationRepository reads the current Git branch, HEAD, and dirty signal through LocalGitExec from the pinned read-only @projectkoios/pi-git integration. Git evidence uses bounded argv execution, deterministic safe environment values, and removal of inherited GIT_* control variables so caller state cannot redirect repository discovery, pathspec interpretation, or trace output. The repository optionally invokes the public pi-intercom list --json CLI with a strict timeout and bounded output, filters the observer process, and retains only sessions whose canonical cwd exactly matches the configured repository root.

Human authority and Pi sessions remain different typed records. Human presence is explicitly not inferred. Session names may expose an explicit task label, but presence does not establish task ownership, delivery, response, completion, or mutation authority. Unavailable pi-intercom evidence is a visible bounded state rather than a dashboard failure.

## Browser and dependency graph

The React application provides deterministic Overview, All Tasks, Dependencies, Collaborators, Active Work, Pi Session, Reviews and Handoffs, and Coordination Risks views. Task selection, graph navigation, prompt drafts, and live stream rendering are browser presentation state only. The task inspector renders exact structured fields from the selected authoritative task node.

DependencyGraphView uses @xyflow/react for read-only graph interaction and Dagre for deterministic directed layout. Every edge comes from an authoritative Project Koios dependency assertion. The graph exposes downstream impact but does not claim readiness, completion, schedule, duration, milestones, deadlines, or critical path.

## Pi and OpenUI boundary

The adaptive preview requires explicit operator actions, creates a disposable no-tool Pi SDK session, and sends only the selected typed task snapshot. The separate browser-session controller owns at most one active AgentSession, creates or resumes only same-cwd Pi-native sessions marked Project Koios control console, accepts opaque session IDs rather than paths, and uses an empty tool allowlist for new sessions. Provider credentials, authentication paths, Pi session-file paths, and tool execution remain server-side.

The server projects the active Pi branch into bounded user, assistant, tool-result, visible custom, compaction-summary, and branch-summary records while omitting system messages, provider thinking, and image bytes. It streams ordered text, transcript, tool, queue, retry, and settled events, rejects implicit concurrent prompt policy, supports explicit abort, and disposes the active handle on shutdown. Pi JSONL remains the only durable transcript and session store.

The restricted OpenUI library may render the controlled dependency graph component. The browser session offers sandboxed rendering only when an existing assistant response already contains an OpenUI root program; it does not make a second model call. Malformed output remains contained and leaves deterministic transcript and task views available.

## Source and test mapping

- `typescript/.npmrc`
- `typescript/package.json`
- `typescript/package-lock.json`
- `typescript/src/projectkoios/control/console/contracts/`
- `typescript/src/projectkoios/control/console/tasks/repository.ts`
- `typescript/src/projectkoios/control/console/tasks/dependencies.ts`
- `typescript/src/projectkoios/control/console/collaboration/repository.ts`
- `typescript/src/projectkoios/control/console/pi/browser-session.ts`
- `typescript/src/projectkoios/control/console/openui/`
- `typescript/apps/control/console/src/server/`
- `typescript/apps/control/console/src/web/`
- `typescript/tests/projectkoios/control/console/`
- `typescript/apps/control/console/tests/`
