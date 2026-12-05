# TypeScript control console

**Status:** Current Bootstrap candidate

**Implementation evidence:** Reusable code under
`typescript/src/projectkoios/control/console/` and the private application under
`typescript/apps/control/console/` implement and test the first read-only
vertical slice. The library is not yet a published or stable product-wide
package.

## Package and configuration

`typescript/package.json` defines the private reusable `@projectkoios/core`
package. `typescript/tsconfig.build.json` emits JavaScript and declarations for
subpath imports rooted at `projectkoios/`; the control-console app remains a
workspace consumer and composition boundary.

`typescript/apps/control/console/control-console.config.json` is the single
operational configuration file. Operator-facing configuration instructions are
in the [configuration guide](../../../../../../userguide/configuration/). It owns the repository root, loopback host, server and
development ports, task-slug expression, document byte/count limits, OpenUI
response limit, and Pi retry count. `server/config.ts` validates that file with
Zod, resolves the repository root relative to the config file, and rejects a
non-loopback host.

The server accepts an optional `--config <path>` argument. Operational limits
are not embedded as independently editable constants in parser, server, Pi, or
Vite code.

## Typed snapshot contracts

`contracts/tasks.ts` defines TypeBox schemas and derived TypeScript types for:

- `MarkdownLink`;
- heading, paragraph, list, list-item, and code blocks;
- `TaskDocument` with a repository-relative source path and ordered blocks;
- `TaskSummary` with slug, title, source checkbox state, group, and source path;
- `TaskProjectSnapshot` with schema identifier
  `projectkoios.control.task-project:1`; and
- `TaskSnapshot` with schema identifier `projectkoios.control.task:1` and
  bounded supporting documents.

`contracts/events.ts` defines the SSE vocabulary: `ready`, `text`, `message`,
`settled`, and `error`. `text` events are incremental; `message` carries the
completed assistant text.

## Task repository

`tasks/repository.ts` uses Unified, Remark, and GFM syntax trees. It does
not use regular expressions or a model to infer Markdown structure. The parser
preserves top-level block order, heading depth, prose, code, links, list order,
and source checkbox state.

The top-level project snapshot comes from `docs/tasks/index.md`. A task slug is
validated against the configured expression and resolves only to
`docs/tasks/<slug>/index.md`. Markdown links beneath that task directory may be
loaded as supporting documents. Links outside the task remain display data and
are not read. A local linked non-Markdown file is rejected.

Before every read, the repository resolves canonical paths and enforces these
boundaries:

1. `docs/tasks` must remain inside the configured repository root;
2. a task directory must remain inside canonical `docs/tasks`;
3. each supporting document must be lexically beneath the task and remain
   there after symlink resolution; and
4. each document and supporting-document count must remain within configured
   limits.

Malformed Markdown is contained as inert syntax-tree text. Missing documents,
unsupported local file types, invalid slugs, canonical escapes, and limit
violations raise `TaskRepositoryError`; they never trigger model fallback.

## HTTP and event server

`typescript/apps/control/console/src/server/main.ts` creates the Fastify
server. Development runs it in the foreground; the bounded Python process
controller may launch the built production module in a detached process session
until the matching stop command terminates it. It exposes:

- `GET /api/project`;
- `GET /api/tasks/:slug`; and
- `GET /api/tasks/:slug/openui` as `text/event-stream`.

The process listens with the validated loopback host and configured port. API
responses are same-origin by default. Production browser assets are served
from `dist/web`; wildcard CORS headers on static assets permit the opaque-origin
sandboxed renderer to load its compiled script and stylesheet, while API routes
do not opt into cross-origin access.

The OpenUI route loads the deterministic task snapshot before hijacking the
response. It forwards typed events in order, aborts the Pi run when the client
connection closes, converts generation failures to a bounded `error` event,
and closes the stream without persisting content.

## Pi session and OpenUI generation

`pi/openui-generator.ts` creates a fresh Pi SDK session for each preview with:

- explicit repository cwd;
- in-memory settings and session managers;
- compaction disabled and configured bounded retries;
- no tools;
- no extensions, skills, prompt templates, themes, or context files; and
- the restricted OpenUI system prompt from `openui/library.tsx`.

`appendBoundedResponse()` rejects text beyond the configured character limit
before forwarding the overflowing delta. `withDisposedSession()` guarantees
session disposal on success, provider failure, output overflow, or prompt
failure. The generator also removes abort listeners and unsubscribes from Pi
events in its inner cleanup boundary.

`openui/library.tsx` defines only `Metric`, `TaskPanel`, and the root
`TaskDashboard`. Their props are Zod-validated strings and component arrays.
Prompt generation disables tool calls, bindings, and built-in functions and
forbids actions, URLs, Markdown, code fences, and facts absent from the typed
snapshot.

## Browser and sandbox

`web/App.tsx` renders project navigation and selected task documents directly
from the deterministic snapshot. Pi/OpenUI availability cannot remove this
view. The adaptive preview is reachable only through the operator's “Open
adaptive preview” action.

`web/Preview.tsx` requires a second explicit “Generate preview” action before
opening the SSE generation path. It reports the Pi provider/model from the
`ready` event, accumulates bounded text events, and sends only OpenUI text and a
streaming flag to the renderer iframe.

`web/RendererPage.tsx` runs in `renderer.html` inside an iframe with
`sandbox="allow-scripts"` and no `allow-same-origin`, navigation, form, popup,
or download capability. Its CSP disables connections, images, fonts, objects,
base URLs, and form actions. The renderer has the exact restricted library,
`toolProvider={null}`, no action handler, and visible diagnostics for malformed
OpenUI. It accepts messages only from its parent browsing context.

No browser component receives Pi credentials, filesystem paths outside the
derived snapshot, filesystem tools, or task mutation authority.

## Source map

- `typescript/package.json`
- `typescript/tsconfig.build.json`
- `typescript/src/projectkoios/control/console/contracts/events.ts`
- `typescript/src/projectkoios/control/console/contracts/tasks.ts`
- `typescript/src/projectkoios/control/console/openui/library.tsx`
- `typescript/src/projectkoios/control/console/pi/openui-generator.ts`
- `typescript/src/projectkoios/control/console/tasks/repository.ts`
- `typescript/apps/control/console/control-console.config.json`
- `typescript/apps/control/console/src/server/config.ts`
- `typescript/apps/control/console/src/server/main.ts`
- `typescript/apps/control/console/src/web/`

## Test and build map

- `typescript/tests/projectkoios/control/console/tasks/repository.test.ts` —
  normal projection, malformed Markdown containment, invalid slugs,
  external-link non-reading, top-level and supporting-document symlink escapes,
  unsupported files, and byte limits.
- `typescript/tests/projectkoios/control/console/pi/openui-generator.test.ts` —
  response-limit enforcement and disposal on failure.
- `typescript/apps/control/console/tests/server/config.test.ts` — relative config
  resolution and loopback-only validation.
- `typescript/apps/control/console/tests/server/main.test.ts` — SSE ordering and
  bounded failure events.
- `typescript/apps/control/console/tests/web/renderer-page.test.tsx` — malformed
  OpenUI diagnostics and no generated script execution.
- `npm run typecheck`, `npm run lint`, `npm test`, `npm run build`, and
  `npm audit --audit-level=high` validate the application.

## Capability

- [Task project dashboard](../../../../../capabilities/task-project-dashboard/)
