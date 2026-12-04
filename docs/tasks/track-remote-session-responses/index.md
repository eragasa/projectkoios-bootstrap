# Track response-required remote sessions

## Priority

**Important later coordination-reliability task; not the immediate next task.**
Multi-repository work depends on remote Pi sessions, and transport delivery does
not prove that a remote session read, answered, or completed an assignment.
However, the implementation and generic-tool ownership boundary require design
work, while repository-session dry-run is already bounded and directly reduces
launch risk. Address response tracking after that dry-run capability and before
lower-impact prompt optimization or lifecycle-documentation work.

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
- Determine whether implementation belongs in Bootstrap-specific coordination
  policy, a bounded Pi extension, or another explicitly accepted owner before
  adding generic runtime code.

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

## Boundaries

Do not create a daemon, workflow engine, persistent queue, role system,
telemetry service, or runtime database. Do not infer completion from delivery,
connection state, elapsed time, or another session's reply. Do not make remote
follow-up an automatic authorization to mutate repositories or start
replacement sessions.
