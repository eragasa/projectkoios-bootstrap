# TypeScript end-to-end testing policy

## Scope

This policy governs browser end-to-end evidence initiated from the Bootstrap
TypeScript workspace. It applies to the production React bundle, browser HTTP
and SSE clients, framed Pi-peer integration, responsive interaction, and the
tracked Playwright harness. It does not replace TypeScript unit tests,
type-checking, lint, production builds, Python verification, or visible
operator review.

## Required boundary

An applicable audit must:

- build the production TypeScript library, server peer, and browser bundle;
- launch a new tracked Python audit command rather than reuse an existing
  server;
- run a real compatible Chrome process through Playwright;
- exercise the real loopback FastAPI HTTP and SSE boundary and the real framed
  TypeScript child-peer lifecycle;
- keep provider and adaptive-generation responses deterministic and offline;
- use one worker unless the audit contract is explicitly redesigned for
  isolated parallel servers;
- treat page errors, browser-console errors, failed application requests,
  containment violations, and incomplete cleanup as failures; and
- write profiles, traces, screenshots, videos, and result files only beneath
  disposable external or operating-system temporary paths.

`PROJECTKOIOS_BOOTSTRAP_PYTHON` and
`PROJECTKOIOS_CHROME_EXECUTABLE` are explicit machine-local inputs. Playwright
must propagate the selected worktree's Python source path so an external
interpreter cannot silently execute Bootstrap code from a different checkout.
Neither path belongs in tracked configuration.

## Applicability

The browser audit is required when a change affects the React application,
browser-visible contracts, HTTP or SSE integration, the framed Pi peer,
repository tools exposed through that peer, console configuration or lifecycle,
responsive behavior, accessibility behavior asserted by the harness, or the
harness itself. A repository-routing-only, generated-document-only, or unrelated
backend change may report the audit as not applicable only with a concrete
reason.

## Outcomes

Record exactly one outcome:

- **passed** — all applicable browser assertions passed and Playwright proved
  browser and server cleanup;
- **failed** — an application, protocol, assertion, browser, or cleanup behavior
  failed;
- **blocked** — Chrome, Node.js, the selected Python environment, or the tracked
  harness could not start; this is not a pass and blocks completion when the
  audit is applicable; or
- **not applicable** — the changed boundary is outside this policy, with a
  concrete reason.

Do not turn blocked or failed evidence into a pass by skipping tests, replacing
Chrome with a DOM-only runner, reusing an unverified server, changing the tested
production bundle, weakening assertions, or suppressing cleanup failures.

## Evidence limits

A passing Playwright run proves only the deterministic browser path and
assertions exercised by the tracked audit. It does not establish general visual
quality, complete accessibility, provider behavior, persistent Pi-session
behavior, release or deployment readiness, or human acceptance.
