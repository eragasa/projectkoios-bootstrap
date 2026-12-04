# Remote-session response obligations

**Status:** Proposed; blocked on a public pi-intercom lifecycle contract

**Implementation evidence:** No production tracker exists. The bounded protocol
probe and sanitized fixture demonstrate that the reviewed public surfaces cannot
represent every required state reliably.

## Operator outcome

A coordinator will be able to distinguish information-only delivery from work
that requires a response and inspect one exact obligation as pending, received,
stalled, cancelled, or superseded. Delivery, connection, and elapsed time will
never be treated as completed work.

## Authority and state

`docs/tasks` remains the durable task authority. Response obligations are
disposable live coordination context keyed by pi-intercom message ID and exact
target endpoint identity. They do not authorize repository mutation, owner
rerouting, replacement sessions, or duplicate task creation.

No live message IDs, transcripts, response queues, or session state may be
written to the repository or another persistent store. Compaction and handoff
may carry only the unresolved identities needed by the active coordination
session.

## Required lifecycle

```text
information-only send ---> delivered/unknown transport fact ---> no obligation

response-required request ---> pending ---> received
                            |       |
                            |       +--> stalled (derived, nonterminal)
                            +--> cancelled
                            +--> superseded ---> replacement pending
```

Every transition is tied to the original message ID. `received` requires a
matching `replyTo`; another message from the same repository or session cannot
satisfy the obligation. `cancelled` must distinguish removal before injection
from a cancellation request delivered after work may already have started.

## Runtime boundaries

pi-intercom owns generic message creation, target endpoint identity, receipts,
matching replies, cancellation, retry, and supersession facts. Bootstrap owns
Project Koios classification and follow-up policy after those facts are exposed
through a public, versioned extension contract. Herdr presence is supporting
evidence only and cannot settle an obligation.

A Bootstrap extension may derive `stalled` from an unresolved obligation, a
reviewed threshold, and current presence. The label is operator-visible and
nonterminal. It triggers no automatic send, cancellation, owner reroute, task
creation, or repository mutation.

## Current observability gap

The reviewed pi-intercom `0.19.0` public surfaces expose send delivery IDs,
explicit and late injected reply relationships, and authored supersession
edges. They do not atomically publish a blocking ask's created message ID, the
matching IDs for its normal successful reply, or terminal cancellation and
receipt transitions. Polling custom session entries cannot recover all of those
relationships and would couple Bootstrap to unversioned implementation records.

Therefore this capability remains proposed. Production implementation stops
until pi-intercom exposes an accepted equivalent lifecycle event.

## Follow-up path

When an exact obligation remains stalled, the coordinator may present these
bounded operator choices:

1. continue waiting;
2. send one explicit follow-up linked to the original ID;
3. cancel or supersede the original message; or
4. start a separately authorized reroute or replacement workflow after a fresh
   task-context preflight.

The console or extension must show which operations are transport actions and
which require separate operator authorization.

## Candidate and validation evidence

- [Remote-session response contract](../../../candidates/remote-session-response-contract.md)
- `python/tests/fixtures/pi_intercom/remote_session_response_public_observations.json`
- `.pi/extensions/remote-session-response-contract.test.mjs`
- `python/tests/projectkoios/bootstrap/harness/test_remote_session_response_contract.py`
