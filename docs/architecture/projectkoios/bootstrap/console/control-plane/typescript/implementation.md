<!-- Generated from specs/json/architecture/projectkoios/bootstrap/console/control-plane/typescript/implementation.json. -->

# TypeScript control-console implementation

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/console/control-plane/typescript/implementation.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/console/control-plane/typescript/implementation.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/console/control-plane/typescript/implementation.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.typescript.control-console`
- Architecture version: `0.12.0`
- Status: **Draft**
- Source SHA-256: `7619fce3a2e8fe5fac1d9e5f4e56c6739c068387fb11ec22b129dab1b5e8ae42`

## Parent relationship and responsibility

The [parent control-plane architecture](../index.md) owns shared lifecycle, authority, persistence, transport, failure, and Python-TypeScript coordination contracts. This overlay records only TypeScript implementation mechanics for the React browser client and the lifecycle-bound framed Pi SDK peer started by Python.

The peer owns Pi SDK AgentSession and SessionManager handles, disposable OpenUI generation, ordered Pi events, and narrow proxy-tool definitions whose effects execute through Python callbacks. React owns browser presentation state. The projectkoios.control namespace remains an unpublished Bootstrap-local candidate rather than a stable product control-plane contract. TypeScript owns no task semantics, repository containment or mutation policy, Git or collaboration evidence, HTTP server, durable application state, provider credentials, workflow state, human-presence inference, or execution authorization.

## Configuration adapter

The peer reads no application configuration file. Python transfers one exact versioned peer record after validating its own frozen DataObjectModel configuration and generated Draft 2020-12 schema. TypeScript loads the tracked Python-generated peer schema, converts it through Zod fromJSONSchema, and maps the validated snake-case wire record into Pi SDK settings and proxy definitions.

- The peer revalidates only its Python-supplied canonical cwd, Pi agent directory, and Pi-native worktree session directory; task, Git, shared-space, document-family, and opaque workspace-identity values are absent from peer configuration.
- Strict proxy definitions derive path, query, read, search, diff, and result bounds from the Python-supplied record instead of maintaining independent numeric policy.
- The TypeScript root retains the exact @projectkoios/pi-git pin for the separate task-context bridge and has no @projectkoios/tasks dependency.
- Production uses the managed Python FastAPI process. Local Vite development is browser-only and requires an independently started managed FastAPI service.
- No TypeScript runtime path installs dependencies or downloads schemas.

## React browser implementation

React consumes Python-produced workspace, task-project, task, task-edit, collaboration, Pi-session, transcript, and stream transport records. It performs no task discovery, schema validation, source-evidence checking, graph analysis, rendering, filesystem mutation, Git review, pi-intercom invocation, or repository-path matching.

The application provides deterministic Overview, All Tasks, Dependencies, Collaborators, Active Work, Pi Session, Reviews and Handoffs, and Coordination Risks views. Task selection, graph navigation, prompt drafts, and live-stream rendering are disposable browser state. DependencyGraphView uses @xyflow/react and Dagre for read-only deterministic layout of authoritative dependency assertions without claiming readiness, completion, schedule, duration, milestones, deadlines, or critical path.

The cross-repository console UI lives in the reusable projectkoios/control/console/ui library namespace rather than beneath the application package. Presentation primitives, console navigation and header chrome, the selected-task inspector, and the hierarchy/dependency-roadmap surface receive Python-produced records and explicit callbacks; they perform no fetching, mutation, authorization, or persistence. Pure roadmap helpers derive display-only hierarchy, filtering, visible rows, and dependency layers from the already validated TaskProjectSnapshot without becoming a second projectkoios.tasks semantic implementation. The apps/control/console package retains browser entrypoints, application orchestration, server composition, and one-off views. This is a reusable Project Koios console surface for configured repositories, not a generic design system or a transfer of browser-runtime authority.

## Pi peer and OpenUI implementation

The browser-session controller owns at most one active AgentSession and creates or resumes only same-cwd Pi-native sessions marked for the Project Koios control console. New repository-agent sessions enable only the reviewed proxy tools named by Python. The definitions cover opaque workspace identity, bounded text read, literal search, digest-guarded exact edit, digest-guarded create or replace, Git status, and explicit-path Git diff. Every definition forwards full-duplex callbacks; TypeScript receives no filesystem, Git, shell, environment, network, commit, push, or authorization authority.

The peer projects the active Pi branch into bounded user, assistant, tool-result, visible custom, compaction-summary, and branch-summary records while omitting system messages, provider thinking, and image bytes. It streams ordered text, transcript, tool, queue, retry, and settled events, rejects implicit concurrent prompt policy, supports explicit abort, and disposes the active handle on shutdown. Pi SessionManager JSONL remains the only durable transcript and session store.

The restricted OpenUI library renders only its controlled component inventory. Adaptive preview requires an explicit operator action and a disposable no-tool session. Browser-session rendering occurs only when an existing assistant response contains an OpenUI root program; it makes no second model call. Malformed output remains contained and leaves deterministic transcript and task views available.

## Browser validation

The tracked Playwright harness builds the production application, clones the selected source HEAD into a disposable Git repository, starts the real Python FastAPI control plane and real TypeScript child against that clone, and launches Chrome. It exercises deterministic views, dependency rendering, collaboration evidence, adaptive preview, Pi-session create, resume, prompt, refresh recovery, abort, HTTP and SSE behavior, responsive containment, keyboard reachability, a successful task edit with generated Markdown and bounded Git review, stale-digest and cross-origin rejection, and a framed TypeScript proxy-tool read, edit, status, diff, and hostile-path rejection. A deterministic audit peer supplies in-memory Pi-session and OpenUI behavior so repeatable validation contacts no model provider, writes no Pi session, mutates only the disposable clone, and proves the selected source checkout remains unchanged.

Profiles, traces, screenshots, logs, and test results are disposable operating-system artifacts. Automated browser evidence is not visual acceptance, release authority, deployment authority, or a substitute for a visible production smoke audit when platform or real Pi SDK behavior changes.

## Source and test mapping

- `typescript/.npmrc`
- `typescript/package.json`
- `typescript/package-lock.json`
- `typescript/src/projectkoios/control/console/contracts/`
- `typescript/src/projectkoios/control/console/pi/browser-session.ts`
- `typescript/src/projectkoios/control/console/pi/tool-proxy.ts`
- `typescript/src/projectkoios/control/console/openui/`
- `typescript/src/projectkoios/control/console/ui/`
- `typescript/apps/control/console/src/server/config.ts`
- `typescript/apps/control/console/src/server/pi-peer.ts`
- `typescript/apps/control/console/src/web/`
- `typescript/playwright.config.ts`
- `typescript/tests/projectkoios/control/console/`
- `typescript/apps/control/console/tests/`
- `specs/json/data-objects/bootstrap/control-console-peer-configuration/schema/v1/schema.json`
- `docs/developer/control-console-browser-audit.md`
