# Pi SDK development notes

These notes support the Bootstrap `add-browser-pi-session` task. They are
implementation research, not task authority or a replacement for the reviewed
candidate and task records.

## Reviewed baseline

- Package: `@earendil-works/pi-coding-agent` `1.8.0`
- Primary documentation:
  - `docs/sdk.md`
  - `docs/sessions.md`
  - `docs/session-format.md`
  - `docs/message-types.md`
- Checked examples:
  - `examples/sdk/01-minimal.ts`
  - `examples/sdk/11-sessions.ts`
  - `examples/sdk/12-full-control.ts`
  - `examples/sdk/13-session-runtime.ts`

The paths above are relative to the installed Pi Coding Agent package.

## Confirmed session contracts

- `createAgentSession()` creates one `AgentSession` that owns a conversation,
  model selection, tools, queued messages, compaction state, and extension
  runtime.
- Sessions are persistent by default. `SessionManager` is authoritative for the
  persisted entry tree and finalized model context.
- `SessionManager.create(cwd)` creates a Pi-native persisted session.
- `SessionManager.open(path)` opens an exact Pi-native session file.
- `SessionManager.continueRecent(cwd)` opens the latest session for a working
  directory or creates one when none exists.
- `SessionManager.list(cwd)` returns sessions available for an explicit working
  directory.
- `SessionManager.inMemory(cwd)` is appropriate only when session-file
  persistence is intentionally excluded.
- `AgentSessionRuntime` is the SDK boundary for replacing the active session
  during new, resume, fork, or import flows. Subscriptions must be rebound after
  replacement.
- `session.dispose()` aborts active work, invalidates extension contexts,
  disconnects the agent, and removes listeners.
- `session.abort()` stops the active operation and waits until the session is
  idle.
- `session.prompt()` resolves after the run and automatic retries finish. A
  prompt submitted while streaming must explicitly select steering or follow-up
  behavior rather than relying on an implicit queue policy.

## Confirmed event contracts

- Subscribe before prompting with `session.subscribe(listener)`.
- `message_update` carries streaming assistant deltas.
- `message_end` carries the authoritative completed message.
- Tool execution and queue events are part of the session event stream.
- `agent_end` ends one low-level run but may be followed by recovery or queued
  work.
- `agent_settled` is the reliable boundary at which Pi will not continue
  automatically.
- The browser transport must preserve event order and tolerate future or custom
  message roles rather than assuming a permanently closed message union.

## Transcript and persistence boundary

- Pi session JSONL is the only durable session and transcript store.
- The console must not copy messages into another database, checkpoint, queue,
  or repository record.
- Session entries form a tree. A browser transcript is a projection of the
  active Pi branch, not a new linear authority.
- Persisted session entries and message values contain prompts, assistant
  responses, tool arguments and results, and potentially sensitive content.
  Browser responses must expose only the selected local session to the same
  loopback origin.
- Provider credentials, authentication paths, session-file paths, and raw
  credential configuration remain server-side.

## Task-aligned implementation direction

The smallest compliant slice should own exactly one active Pi session in the
server process and provide typed loopback operations for:

1. creating a new Pi-native session or resuming one explicitly selected
   Pi-native session;
2. reading a deterministic projection of the active branch;
3. submitting one prompt with an explicit busy-session policy;
4. streaming ordered lifecycle, message, and tool events;
5. aborting the active run; and
6. disposing the session on server shutdown.

The browser should keep only presentation state. Reconnection should recover
current state from the active `AgentSession`/`SessionManager`, not from a
browser-owned transcript cache.

## Implemented first-slice decisions

- The browser transport projects `message_update` text deltas,
  `entry_appended` transcript entries, tool start/update/end events, queue
  counts, retry notices, and `agent_settled`. It does not expose provider
  thinking blocks.
- The server owns one fixed `AgentSession` at a time. New and resume operations
  replace it only while idle, so `AgentSessionRuntime` is not required for this
  bounded slice.
- New sessions use `SessionManager.create(cwd)` and are marked with the exact
  Pi-native session name `Project Koios control console`.
- Resume accepts an opaque session ID only. The server resolves it with
  `SessionManager.findById(cwd, id)` and rejects sessions whose stored cwd or
  Pi-native name does not match. Browser callers never submit session paths.
- The extracted peer validates one schema-identified peer-configuration record
  serialized by Python; that record carries Pi/OpenUI limits, enabled proxy
  names, proxy-schema maxima, and callback timeout. Python's frozen
  `DataObjectModel` records generate the Draft 2020-12 schema, and TypeScript
  consumes that artifact through Zod `fromJSONSchema` instead of declaring a
  second configuration schema. The peer registers only proxy-tool definitions
  explicitly enabled by Python. The reviewed set contains opaque workspace identity, bounded text
  read, literal search, digest-guarded exact edit, digest-guarded create or
  replace, Git status, and explicit-path Git diff. TypeScript owns only strict
  proxy definitions, descriptions, and callback forwarding; Python owns containment,
  filesystem and Git effects, protected records, cancellation commit points,
  and the writable-agent lease, which is acquired only when edit or write is
  enabled. The event contract projects ordered tool
  start, update, and end evidence.
- The transcript is a bounded projection of `SessionManager.getBranch()`.
  System messages and thinking blocks are omitted; image bytes are replaced by
  media-type placeholders; user, assistant, tool-result, visible custom,
  compaction-summary, and branch-summary content is retained.
- Busy sessions reject replacement and a second prompt rather than inventing an
  implicit steering or follow-up policy.
- Prompt, event content, projected transcript entries, and returned session
  summaries use explicit configured bounds. Mutating API requests with a
  foreign browser `Origin` are rejected.
- Assistant text is offered to the existing sandboxed renderer only when it
  already contains an OpenUI `root =` program. No second model call is made.
- The browser holds only presentation state. Refresh and reconnection rebuild
  the transcript from Pi-native session state.

## Current validation evidence

- TypeScript type checking and lint pass.
- Reusable-library tests pass with transcript projection, exact-ID resume,
  unrelated-session rejection, ordered events, overflow abort, busy-state, and
  failure-recovery coverage.
- Application tests pass with typed create/resume, prompt SSE ordering, prompt
  limits, foreign-origin rejection, explicit abort, disposal, and contained
  existing-response OpenUI coverage.
- The production build starts through `projectkoios-bootstrap console start`.
  A loopback smoke test created one browser session with only the reviewed
  Python proxy tools, returned its model metadata and empty transcript, and
  stopped cleanly without submitting a
  provider prompt or creating a persisted conversation.

## Remaining review questions

- Whether branching, explicit steering/follow-up queues, or model selection
  earn separate browser contracts after this single-session slice is used.
