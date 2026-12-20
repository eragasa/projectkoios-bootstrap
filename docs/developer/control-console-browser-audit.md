# Control-console browser audit

## Purpose

The control console is a web application, so unit tests, server route tests,
type checking, linting, and a production build are necessary but not sufficient
acceptance evidence. A browser audit exercises the complete local path:

```text
Chrome -> React application -> Python FastAPI HTTP/SSE -> framed Pi peer
```

The repeatable audit harness is tracked in the repository. Only disposable run
artifacts are ephemeral.

## Durable harness and ephemeral artifacts

Tracked development assets:

- `typescript/playwright.config.ts`;
- `typescript/apps/control/console/tests/e2e/console.spec.ts`;
- `python/src/projectkoios/bootstrap/console/cli/browser_audit.py`; and
- the pinned `@playwright/test` development dependency and `test:e2e` script.

The following remain outside Git and may be deleted after each run:

- the temporary Chrome profile;
- screenshots and traces retained after a failed test;
- test result files;
- the console PID and bounded runtime log; and
- the temporary loopback server process.

This separation preserves a reusable audit procedure without creating a browser
session database, test-results archive, daemon, work queue, or second transcript
store.

## Governing policy

The [Python end-to-end testing policy](../policy/dev/python/end-to-end.md)
governs the FastAPI, repository-tool, framed-peer, interpreter, and cleanup
boundary. The
[TypeScript end-to-end testing policy](../policy/dev/typescript/end-to-end.md)
governs Playwright applicability, production browser execution, outcomes, and
evidence limits. This document is the executable procedure; it does not weaken
or duplicate those policies.

## Prerequisites

- Node.js satisfying the TypeScript workspace engine requirement;
- an installed TypeScript workspace (`npm install` from `typescript/`);
- a Python environment containing the dependencies pinned by
  `python/pyproject.toml`; and
- Google Chrome available through Playwright's `chrome` channel.

The audit uses `PROJECTKOIOS_BOOTSTRAP_PYTHON` when supplied and otherwise uses
`python/.venv/bin/python3.14` in the selected worktree. An explicit interpreter
is required when validation reuses an environment outside that worktree:

```bash
export PROJECTKOIOS_BOOTSTRAP_PYTHON=/absolute/path/to/python
```

A different compatible Chrome executable may also be selected explicitly:

```bash
export PROJECTKOIOS_CHROME_EXECUTABLE=/absolute/path/to/chrome
```

These values are local development inputs and are not stored in configuration
or repository files.

## Automated end-to-end audit

Run from the TypeScript workspace:

```bash
cd typescript
npm run test:e2e
```

The command performs a production build, starts the real loopback-only FastAPI
control plane with its framed TypeScript peer through the
`projectkoios.bootstrap.console.cli.browser_audit` command, launches real
headless Chrome, and then shuts down the Python server, peer, and browser. The
Playwright configuration resolves the selected worktree and exports its Python
source path, so an explicitly configured interpreter cannot silently import
Bootstrap code from a different checkout. Browser artifacts are written beneath
the operating-system temporary directory rather than the repository.

The command clones the selected source HEAD into a temporary Git repository,
copies only the freshly built browser assets into that clone, and runs all
mutable application behavior against the clone. The source checkout therefore
remains immutable while the real Python task-management and collaboration
applications perform a successful digest-guarded task edit, render its Markdown,
return bounded Git evidence, and reject reuse of the stale digest.

The audit starts the production minimal TypeScript peer and its Python callback
boundary while a wrapper supplies deterministic in-memory Pi-session and OpenUI
behavior. One exact audit prompt traverses the framed TypeScript proxy-tool
callback path to read and edit the clone's README, inspect Git status and diff,
and reject an escaping path. It contacts no model provider and writes no Pi
session. The real provider prompt and Pi-native persistence remain covered
separately by peer, controller, and production command smoke tests.

The browser audit covers:

- loading the production React bundle without page, console, or server errors;
- all deterministic console views and dependency-graph rendering;
- document-grouped hierarchical dependency-roadmap expansion,
  ancestor-preserving filtering, exact prerequisite-to-dependent connectors,
  clickable and keyboard-reachable task markers, selected-task centering,
  selection highlighting, independently collapsible desktop navigation and
  inspector panes, and the compact task inspector with collapsed contract
  sections;
- the sandboxed adaptive preview with deterministic OpenUI output;
- browser Pi-session creation, resume, prompt streaming, transcript rendering,
  refresh recovery, explicit abort, and contained OpenUI rendering through
  typed HTTP/SSE contracts;
- the project, task-edit precondition, collaboration, and Pi-session APIs;
- successful task JSON and generated-Markdown mutation with bounded Git review;
- stale-digest and cross-origin mutation rejection after the successful edit;
- one framed proxy-tool edit, status, diff, and hostile-path rejection inside
  the disposable Git clone;
- proof that the selected source checkout remains unchanged;
- narrow-viewport horizontal containment and constrained-width task-inspector
  reachability through the visible task-details drawer, close control, and
  Escape key;
- basic keyboard reachability and button naming; and
- cleanup of the FastAPI server, TypeScript peer, and browser.

A passing run is browser-execution evidence. It does not by itself establish
visual quality, scientific validity, release readiness, deployment authority,
or operator acceptance.

## Installed-runtime lifecycle smoke

Run the deterministic production-process and real Pi SDK lifecycle check from
the repository root:

```bash
scripts/verify-control-console-runtime-smoke
```

The command clones the selected source HEAD, reuses the local installed
TypeScript dependencies, and gives the fixture an isolated Pi agent directory.
It creates one browser-owned Pi-native JSONL session through Pi's real
`SessionManager`, starts the production `console start` process composition,
lists and resumes the exact session through the real TypeScript peer, stops the
managed process, restarts it, and proves the same session can be listed and
resumed again. It submits no prompt, contacts no provider, copies no credential,
and deletes the clone and isolated Pi state after proving both managed processes
and runtime-state files terminated.

A zombie process is treated as exited during the graceful stop wait. PID reuse
and a live process with changed command identity remain fail-closed and are never
force-stopped.

## Visible production smoke audit

When changing production FastAPI, Pi SDK integration, browser layout, or
platform-specific process behavior, also run the installed console against the
real server:

```bash
projectkoios-bootstrap console start
# Open http://127.0.0.1:4320/ in Chrome and perform the checklist below.
projectkoios-bootstrap console stop
```

Inspect these observable outcomes:

1. Overview loads without an error panel or browser-console error.
2. All Tasks groups authoritative nodes by task document, expands and collapses
   declared decomposition children, preserves matching ancestors while
   filtering, and aligns those rows with exact dependency-layer connectors.
   The layer columns are explicitly not dates, durations, readiness, or a
   critical path. Selecting either a hierarchy row or a chart marker opens the
   compact inspector, centers the active marker in its roadmap viewport, and
   highlights its immediate prerequisite and dependent edges.
3. Dependencies renders only declared edges.
4. Collaborators and Active Work clearly distinguish durable authority from
   ephemeral session and Git evidence.
5. Reviews and Handoffs remains explicit about facts the task schema does not
   assert.
6. Coordination Risks reports only deterministic graph, session-name,
   explicit-task-label, and dirty-worktree evidence.
7. Pi Session can create or resume a browser-owned Pi-native session, submit a
   prompt, stream ordered events, abort, and recover after refresh.
8. Adaptive and assistant-produced OpenUI remain contained in sandboxed frames.
9. Narrow and desktop layouts remain readable without unintended horizontal
   overflow; at constrained widths, Task details opens the selected task in a
   fully visible drawer that can be closed with its button or the Escape key.
   At desktop widths, the left navigation collapses to an accessible icon rail,
   the right task inspector collapses independently, and reopening either pane
   preserves the active console view.
10. The browser network panel exposes no credentials, authentication paths, Pi
    session-file paths, or bridge invocation details.

Operator confirmation applies only to these visible outcomes. It does not
transfer responsibility for the technical checks or authorize release,
deployment, remote binding, or additional task scope.

## Stop conditions

Stop the audit and report a blocking finding when:

- the server binds outside literal loopback;
- any deterministic view returns an internal server error;
- Chrome reports an uncaught page error or failed application request;
- the deterministic audit mutates the selected source checkout or any path
  outside its disposable Git clone;
- the audit requires a real provider credential for deterministic coverage;
- test output is written into tracked repository paths; or
- cleanup cannot prove that the browser and server processes terminated.
