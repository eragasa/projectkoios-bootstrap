# Bootstrap capabilities

Capability pages describe durable operator-visible behavior across source files,
languages, and runtime boundaries. They identify authoritative inputs, derived
outputs, authority limits, failure behavior, participating source architecture,
and validation evidence.

Capabilities are not tasks. Their delivery and progress remain in
`docs/tasks`; implementation details remain in the parent-first component tree
under `docs/architecture/projectkoios/bootstrap`.

## Current capabilities

- [Task project dashboard](task-project-dashboard/) — a deterministic and
  optionally adaptive local view over reviewed `docs/tasks` project and task
  documents.

## Proposed capabilities

- [Remote-session response obligations](remote-session-response-obligations/) —
  disposable exact-message tracking that distinguishes delivery from a reply;
  production work is blocked on public pi-intercom lifecycle visibility.
