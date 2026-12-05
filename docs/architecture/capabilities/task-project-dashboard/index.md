# Task project dashboard

**Status:** Current Bootstrap candidate

**Implementation evidence:** Reusable TypeScript source, the control-console
application, and mapped tests implement the bounded first vertical slice.

## Operator outcome

An operator can open a local browser page, inspect the top-level Bootstrap
project task index, select a task, read its decomposition and linked documents,
and optionally open an adaptive OpenUI rendering of the same reviewed content.
The deterministic view remains available when Pi or OpenUI is unavailable.

## Authoritative inputs

- `docs/tasks/index.md` is the top-level project-management page.
- `docs/tasks/<task-slug>/index.md` is the selected task's decomposition page.
- Linked Markdown beneath that task directory may provide durable supporting
  detail.

Markdown remains authoritative. The dashboard does not write task state,
complete checkboxes, infer status, or persist a second registry.

## Data flow

```text
bounded docs/tasks Markdown
           |
           v
 deterministic parser
           |
           v
 typed task snapshot
      |            |
      v            v
stable browser   no-tool Pi session
view                  |
                      v
              OpenUI Lang stream
                      |
                      v
              sandboxed preview
```

## Projection contract

The projection preserves:

- project and task titles;
- section headings and order;
- prose blocks required for task meaning;
- task-list checked state and labels;
- repository-relative source paths;
- reviewed Markdown links; and
- selected supporting documents beneath the task directory.

The projection rejects path traversal, symlink escape, unsupported file types,
malformed roots, and configured file-count or byte limits. A parse failure is
visible and does not fall back to model interpretation.

## Pi and provider boundary

The adaptive view receives the typed snapshot, not unrestricted filesystem
access. The first Pi session has no tools and is disposable and in memory.
Generation is operator initiated. The UI shows the selected model and provider
because the snapshot may be transmitted to that configured provider.
Credentials remain in the server-side Pi runtime.

## OpenUI boundary

OpenUI is a renderer over the typed snapshot. It is not the task parser or task
authority. The restricted library contains presentation components only and
has no queries, mutations, external resources, navigation, forms, downloads,
or custom actions. The renderer receives no tool provider and executes no
generated JavaScript, HTML, or component imports.

## Runtime and state

The server binds only to loopback and serves a same-origin browser and API. It
has no OAuth or account subsystem. Sessions, event subscriptions, response
buffers, and preview identities are disposable in-memory runtime values and are
lost at shutdown. Prompt and response bodies are not logged or committed.

An installed Bootstrap environment exposes:

```bash
projectkoios-bootstrap console start
projectkoios-bootstrap console stop
```

Start builds the current TypeScript workspace, launches the direct Node server,
and returns only after the project endpoint is healthy. Stop validates the PID
against an unpredictable process token before sending `SIGTERM`. The controller
stores only disposable process identity and one per-run server log under the
operating-system temporary directory; it creates no service, autostart entry,
runtime database, or repository state.

## Source architecture

- [TypeScript control console](../../src/typescript/projectkoios/control/console/)

## Validation evidence

- exact Markdown ordering and checkbox preservation;
- task-root containment and symlink-escape rejection;
- deterministic snapshot serialization;
- no-tool in-memory Pi session construction and disposal;
- bounded event ordering and output size;
- loopback and same-origin enforcement;
- restricted OpenUI component and action behavior;
- malformed OpenUI diagnostics and deterministic fallback; and
- TypeScript checking, lint, tests, and production build.
