# Bootstrap architecture

## Scope

These pages describe Bootstrap-local coordination and harness-candidate
architecture. They do not establish product or cross-repository architecture,
which remains owned by `projectkoios`.

Architecture documentation has two complementary views:

- [capabilities](capabilities/) describe operator-visible behavior and contracts
  across runtime boundaries; and
- [source architecture](src/) describes the implementing code, symbols, state,
  algorithms, failure behavior, and mapped tests by implementation language.

A page marked **Proposed** documents an accepted implementation direction but
must identify that implementation evidence is absent. A page becomes
**Current** only when its mapped source and tests exist. Candidate plans and
promotion limits remain under `docs/candidates`; project decomposition remains
under `docs/tasks`.

## Current architecture

- [Adapter and integration boundaries](adapters.md)
- [Task project dashboard](capabilities/task-project-dashboard/)
- [Python Bootstrap package](src/python/projectkoios/bootstrap/)
- [TypeScript control console](src/typescript/projectkoios/control/console/)

## Proposed architecture

- [Remote-session response obligations](capabilities/remote-session-response-obligations/)

## Documentation rule

Capability and source pages must link each other rather than duplicate prose.
Capability pages own end-to-end outcomes, authority, and contracts. Source
pages own implementation mechanics and exact source/test mappings. Generated
API references may supplement these pages but do not replace either view.
