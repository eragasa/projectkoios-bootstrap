# Python end-to-end testing policy

## Scope

This policy governs the Python-owned portion of an end-to-end test that crosses
the Bootstrap control-console browser boundary. It applies to the FastAPI
application, HTTP and SSE adapters, repository-tool callbacks, framed Pi-peer
lifecycle, configuration, and cleanup behavior. It does not replace unit,
integration, schema, type, lint, or installed-package checks.

## Required boundary

An applicable browser audit must run the real Python application composition
from the selected Git worktree. Development commands that start the audit live
under `projectkoios.bootstrap.console.cli`; tests and Playwright configuration
may invoke those commands but must not become an alternate process or policy
authority.

The command must:

- bind only to literal loopback;
- import Bootstrap Python source from the selected worktree;
- use `PROJECTKOIOS_BOOTSTRAP_PYTHON` when supplied and otherwise use that
  worktree's `python/.venv/bin/python3.14`;
- reject an unavailable interpreter instead of falling back to another
  checkout or ambient package installation;
- use deterministic local replacements only for external model-provider,
  Pi-session persistence, and adaptive-generation effects explicitly outside
  the audit contract;
- exercise the real FastAPI routes, application services, framed child-peer
  lifecycle, and repository containment relevant to the changed boundary; and
- terminate the server, child peer, and pending streams after success, failure,
  cancellation, or browser disconnect.

Machine-specific interpreter paths, credentials, browser profiles, logs,
traces, screenshots, and test results are runtime inputs or disposable
artifacts and must not be committed.

## Applicability

Python end-to-end evidence is required when a change affects browser-facing
FastAPI routes, SSE ordering or cancellation, service composition, the framed
Pi peer, repository tools exposed to the agent, control-console configuration,
process lifecycle, or the audit command itself. It is not required for a change
that cannot affect those boundaries, such as a repository-routing-only or
prose-only change, when the validation report records why it is not applicable.

## Outcomes

Record exactly one outcome:

- **passed** — browser assertions passed and Python server and child cleanup
  completed;
- **failed** — application, protocol, containment, cancellation, or cleanup
  behavior violated the contract;
- **blocked** — a declared prerequisite or the tracked harness could not start;
  this is not a pass and blocks completion when the audit is applicable; or
- **not applicable** — the changed boundary is outside this policy, with a
  concrete reason.

Do not obtain a pass by skipping assertions, using a mock-only application,
reusing an existing server, relaxing loopback or containment, contacting a real
provider, or omitting cleanup.

## Evidence limits

A passing deterministic browser audit is software evidence for the exercised
local path. It does not establish visual quality, accessibility acceptance,
scientific validity, publication readiness, release readiness, deployment, or
operator acceptance. Visible production smoke and protected operational actions
remain separate evidence and authorization boundaries.
