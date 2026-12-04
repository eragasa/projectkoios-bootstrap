# Remote-session response contract

## Lifecycle

**Evidence-only candidate; production tracking is blocked on upstream public
observability.** The bounded investigation records the Project Koios policy
boundary and the pi-intercom protocol evidence available to another Pi
extension. It does not install a tracker or write live coordination state.

## Purpose

A coordinator must not treat transport delivery as a reply or completed work.
For response-required work it needs the exact outbound message identity and a
matching lifecycle that can distinguish pending, received, stalled, cancelled,
and superseded states across unrelated traffic.

The candidate evaluates whether that lifecycle can be implemented through the
public Pi extension and pi-intercom extension contracts rather than by importing
pi-intercom internals, reading broker files, or forking the package.

## Reviewed baseline

The evidence snapshot covers:

- Pi Coding Agent `1.8.0` extension events, `pi.events`, custom messages,
  custom entries, tool lifecycle events, and `SessionManager` reads; and
- pi-intercom `0.19.0` tool results, durable `intercom_sent` and
  `intercom_received` entries, injected `intercom_message` details, and the
  public extension API in `extension-api.ts`.

`python/tests/fixtures/pi_intercom/remote_session_response_public_observations.json`
contains sanitized representative shapes. The Node contract test checks only
those reviewed public observations; it contains no session IDs, transcripts,
broker records, or live message state.

## State evidence

| Required state or edge | Public evidence | Result |
|---|---|---|
| Information-only classification | `send` is visible in `tool_call`; `noWake: true` explicitly avoids starting an idle turn. | Available as Bootstrap policy. |
| Response-required classification | `ask` is visible in `tool_call` and blocks until a reply or failure. | Available before delivery, but not yet joined to the created message ID. |
| Outbound message identity | A completed `send` result includes `details.messageId`. A blocking `ask` appends an `intercom_sent` custom entry while waiting. | Incomplete: the ask entry does not expose `action`, `expectsReply`, or `toolCallId`, so another extension cannot atomically associate it with the active ask. |
| Transport receipt | `send` results expose `socket_delivered`, `queued`, `failed`, or `unknown`. pi-intercom internally receives richer message receipts. | Delivery is visible; the receipt stream is not published through the public extension event bus. |
| Matching reply | Injected ordinary replies expose `replyTo`; demoted late replies expose `lateReplyTo`. | Available for those injected messages. |
| Successful blocking-ask reply | pi-intercom matches the reply internally, then appends `intercom_received`. | Insufficient: the successful tool result omits both IDs and the received entry omits `replyTo`, so exact correlation is not publicly inspectable. |
| Pending | Requires a response-required operation joined to its exact outbound ID. | Insufficient because blocking-ask creation lacks an atomic public identity event. |
| Received | Requires the matching reply ID and original `replyTo`. | Insufficient for the normal successful blocking-ask path. |
| Stalled | Bootstrap may derive this from an unresolved pending obligation, a reviewed elapsed-time threshold, and current target presence. | Blocked until pending identity is reliable; elapsed time alone never implies failure or permission to reroute. |
| Cancelled | `cancel` returns that the cancellation request was delivered. Internal receipts distinguish `cancelled` from `cancellation_requested`. | Insufficient: terminal cancellation state is not public. |
| Superseded | A successful replacement tool call exposes `supersedes` and the replacement `messageId`. | The authored edge is visible; final receiver-side lifecycle remains internal. |

Polling `SessionManager.getEntries()` for undocumented pi-intercom custom-entry
shapes would not close the contract. It still cannot recover the exact matching
edge for a normal successful ask, and it would couple Bootstrap to implementation
records rather than a versioned pi-intercom extension API.

## Ownership decision

### pi-intercom upstream

Generic transport lifecycle visibility belongs in pi-intercom. A public,
versioned event should expose, at minimum:

- outbound message creation before a blocking wait begins;
- message ID, exact target session ID and endpoint epoch, operation kind, and
  whether a response is required;
- delivery and receiver receipt transitions;
- matching reply message ID and original `replyTo`;
- cancellation and supersession transitions, including whether work was only
  requested to stop or was removed before injection; and
- timestamps and bounded diagnostic detail.

The event may use `pi.events` or the existing pi-intercom extension channel, but
it must be available without importing package-private client or broker objects.
It should describe transport facts, not Project Koios task or authorization
policy.

### Bootstrap after that contract exists

Bootstrap may own a bounded local extension that:

- requires `ask` when later coordinator work depends on a response;
- requires an explicitly information-only `send` for messages that create no
  response obligation;
- keeps a disposable, branch-aware live map keyed by exact message ID and target
  endpoint identity;
- derives an operator-visible `stalled` label without inferring completion;
- carries unresolved identities through compaction or explicit handoff; and
- requires a fresh task-context preflight before owner rerouting, replacement
  launch, or duplicate-task creation.

That extension must not write live IDs to the repository, session-independent
storage, a database, or a second task queue.

### Not owned here

Pi core does not need Project Koios coordination semantics, and Herdr owns pane
placement rather than message lifecycle. Bootstrap must not fork pi-intercom,
read its broker mailbox or pending-ask files, or duplicate its reply tracker.

## Stop decision

No production response tracker is added in this slice. The missing blocking-ask
identity/reply edge and terminal receipt visibility prevent the task's required
states from being represented reliably through public contracts. The next
implementation action is an independently authorized upstream pi-intercom API
change or an accepted equivalent public event; only then should Bootstrap add
policy and presentation.

## Validation

`.pi/extensions/remote-session-response-contract.test.mjs` proves against the
sanitized fixture that:

- ask classification is public before delivery but its message ID is not;
- the sent entry has an ID but no operation or tool-call identity;
- successful ask result records do not expose the exact reply edge;
- ordinary send delivery does not claim a response;
- explicit and late injected replies preserve their original IDs;
- cancellation confirms a request, not terminal cancellation;
- supersession preserves the authored replacement edge; and
- the public event names contain no receipt, control, or matching-reply event.
