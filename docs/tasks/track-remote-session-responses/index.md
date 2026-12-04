# Track response-required remote sessions

## Status

The bounded ownership and protocol investigation is complete. The reviewed Pi
Coding Agent `1.8.0` and pi-intercom `0.19.0` public contracts do not expose a
blocking ask's message identity and matching successful reply edge atomically,
or terminal receipt and cancellation transitions. Production tracking stops
until pi-intercom provides an accepted public lifecycle event. See
[`docs/candidates/remote-session-response-contract.md`](../../candidates/remote-session-response-contract.md).

## Priority

**Next coordination-reliability capability after its upstream observability
blocker is resolved.** Multi-repository work depends on remote Pi sessions, and
transport delivery does not prove that a remote session read, answered, or
completed an assignment. The repository-session dry-run prerequisite is
complete. Response tracking still outranks lower-impact prompt optimization or
lifecycle-documentation work, but Bootstrap must not implement it by polling
unversioned pi-intercom records or duplicating package internals.

## Outcome

A coordinator can distinguish an informational remote send from work that
requires a response, retain the corresponding intercom message identity in
live session context, and report whether the response is pending, received,
stalled, cancelled, or superseded without treating delivery as completion.

Tracking remains disposable coordination state. It must not create a second
work queue, task registry, transcript store, or repository record of live
sessions.

## Scope

- Classify each outbound intercom operation as information-only or
  response-required before sending it.
- Use response-bearing intercom operations when later work depends on a reply.
- Retain the exact outbound message ID and target session identity in live Pi
  context, including through compaction or an explicit handoff.
- Associate a reply, cancellation, retry, or superseding message with the
  original message ID rather than matching only by repository or session name.
- Surface a non-response as pending or stalled; never silently convert it into
  success, absence, or permission to duplicate the task.
- Require a fresh task-context preflight before rerouting ownership, opening a
  replacement session, or creating a duplicate task because a remote session
  did not answer.
- Define a bounded operator-visible follow-up path for a remote that remains
  connected but does not respond.
- Keep Project Koios classification, stalled-state policy, and guarded
  follow-up in a bounded Bootstrap extension after generic lifecycle facts are
  publicly available.
- Route missing generic message-creation, reply, receipt, cancellation, and
  supersession visibility to pi-intercom rather than duplicating it in
  Bootstrap.

## Validation

- An information-only send completes without creating an expected-response
  obligation.
- A response-required request remains visibly pending after transport delivery
  and becomes complete only when its matching reply arrives.
- A late reply is associated with the original message after unrelated remote
  traffic occurs.
- Cancellation, retry, and supersession retain an inspectable relationship to
  the original message ID.
- Multiple simultaneous repositories and sessions cannot satisfy one another's
  response obligations accidentally.
- A non-responsive remote produces an explicit stalled outcome and does not
  trigger automatic duplicate creation, owner rerouting, or mutation.
- No live message IDs, response queues, transcripts, or session status are
  written to the repository.
- Direct review of the pinned Pi and pi-intercom public contracts documents the
  current observability gap without inventing a Bootstrap source unit to test.

## Boundaries

Do not create a daemon, workflow engine, persistent queue, role system,
telemetry service, or runtime database. Do not infer completion from delivery,
connection state, elapsed time, or another session's reply. Do not make remote
follow-up an automatic authorization to mutate repositories or start
replacement sessions.
