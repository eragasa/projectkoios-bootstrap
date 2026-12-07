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
- `python/tests/projectkoios/bootstrap/console/browser_audit_server.py`; and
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

## Prerequisites

- Node.js satisfying the TypeScript workspace engine requirement;
- an installed TypeScript workspace (`npm install` from `typescript/`); and
- Google Chrome available through Playwright's `chrome` channel.

A different compatible Chrome executable may be selected explicitly:

```bash
export PROJECTKOIOS_CHROME_EXECUTABLE=/absolute/path/to/chrome
```

The value is a local development input and is not stored in configuration or
repository files.

## Automated end-to-end audit

Run from the TypeScript workspace:

```bash
cd typescript
npm run test:e2e
```

The command performs a production build, starts the real loopback-only FastAPI
control plane with its framed TypeScript peer, launches real headless Chrome,
and then shuts down the Python server, peer, and browser. Browser
artifacts are written beneath the operating-system temporary directory rather
than the repository.

The real Python task-management and collaboration applications supply task and
live-evidence reads and validate a stale-digest edit rejection. The audit starts
the production minimal TypeScript peer and its Python callback boundary while a
wrapper supplies deterministic in-memory Pi-session and OpenUI behavior. It
exercises browser create, prompt, stream, transcript, contained-OpenUI, and
preview behavior without contacting a model provider or writing a Pi session.
The real Pi SDK provider, proxy-tool execution, and Pi-native persistence remain
covered separately by peer, callback, controller, and production command smoke
tests.

The browser audit covers:

- loading the production React bundle without page, console, or server errors;
- all deterministic console views and dependency-graph rendering;
- task filtering, selection, and the task inspector;
- the sandboxed adaptive preview with deterministic OpenUI output;
- browser Pi-session creation, resume, prompt streaming, transcript rendering,
  refresh recovery, explicit abort, and contained OpenUI rendering through
  typed HTTP/SSE contracts;
- the project, task-edit precondition, collaboration, and Pi-session APIs;
- stale-digest and cross-origin mutation rejection without repository changes;
- narrow-viewport horizontal containment;
- basic keyboard reachability and button naming; and
- cleanup of the FastAPI server, TypeScript peer, and browser.

A passing run is browser-execution evidence. It does not by itself establish
visual quality, scientific validity, release readiness, deployment authority,
or operator acceptance.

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
2. All Tasks filters and selects authoritative task nodes.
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
   overflow.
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
- the deterministic audit produces a successful task or repository mutation;
- the audit requires a real provider credential for deterministic coverage;
- test output is written into tracked repository paths; or
- cleanup cannot prove that the browser and server processes terminated.
