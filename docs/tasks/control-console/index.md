# Build the local read-only Pi/OpenUI control console

## Outcome

Provide a self-hosting local project-management view over the reviewed
`docs/tasks` records. The first running slice reads this task and the top-level
task index, maps their structure deterministically, and renders both a
stable browser view and an optional adaptive OpenUI view.

The console is a derived view. Authoritative task JSON remains under
`specs/json/tasks`; generated Markdown under `docs/tasks` is review output. The
console does not create a second task registry, infer completion, or write status
back to repositories.

## Architecture

- [Bootstrap architecture](../../architecture/)
- [Task project dashboard capability](../../architecture/capabilities/task-project-dashboard/)
- [Control-console architecture](../../architecture/projectkoios/bootstrap/console/control-plane/)
- [TypeScript implementation overlay](../../architecture/projectkoios/bootstrap/console/control-plane/typescript/implementation.md)
- [Control-console candidate contract](../../candidates/control-console.md)

## Decomposition

### Governance and architecture seed

- [x] Permit the bounded local control-console candidate without weakening the
  prohibitions on daemons, persistent runtime state, workflow engines, or
  independent task authority.
- [x] Establish capability and source-oriented architecture documentation.
- [x] Record the candidate's authority, privacy, state, and extraction limits.

### Task document mapping

- [x] Read the bounded `docs/tasks/index.md` project page.
- [x] Read one selected `docs/tasks/<task-slug>/index.md` decomposition page and
  its linked Markdown documents beneath the same task directory.
- [x] Parse headings, prose, links, and task-list items deterministically rather
  than asking a model to infer authoritative state.
- [x] Emit a typed snapshot that preserves source paths and Markdown order.
- [x] Reject traversal, symlink escape, unsupported files, and configured size
  or count limits.

### Deterministic project dashboard

- [x] Render the top-level project sections and task links.
- [x] Render a selected task's outcome, decomposition, linked documents, and
  source evidence.
- [x] Keep the deterministic view available when Pi or OpenUI is unavailable.
- [x] Bind the foreground development server only to loopback with same-origin
  browser and API access and no OAuth or user-account subsystem.

### Pi and OpenUI adaptive view

- [x] Construct an in-memory Pi session from the typed task snapshot without
  filesystem tools.
- [x] Stream bounded lifecycle and text events to the browser.
- [x] Generate OpenUI Lang against one restricted component library shared by
  the prompt and renderer.
- [x] Open the adaptive view only from a user action.
- [x] Render it in a sandbox that has no tool provider, navigation authority,
  arbitrary HTML or script execution, or provider credentials.

### Validation and closeout

- [x] Cover normal parsing, malformed Markdown, path escape, size limits,
  streaming failure, malformed OpenUI, disposal, and loopback enforcement.
- [x] Pass TypeScript checking, lint, tests, and production build from a clean
  install.
- [x] Update proposed architecture pages to current with exact source and test
  evidence.
- [x] Assess whether the candidate remains Bootstrap-specific or has earned an
  explicit retained or extracted owner.

## Initial implementation boundary

The first slice covers this Bootstrap repository only. Cross-repository
worktrees, live Pi-session inventory, explicit-CWD repository inspection, task
mutation, Herdr control, and durable browser state are later capabilities and
are not prerequisites for proving the self-hosting task dashboard.

The Pi model may use the operator's configured provider through the server.
Provider credentials remain server-side. The first slice sends only the typed
task snapshot selected by the operator and does not give Pi filesystem tools.
It does not use OpenUI Gateway or introduce another provider credential.

## Completion gate

The task is complete when the console can display its own top-level task entry
and decomposition from reviewed Markdown, produce a user-initiated sandboxed
OpenUI rendering from the same typed snapshot, preserve the deterministic view
as the factual fallback, and pass the declared validation without persisting
runtime task state.
