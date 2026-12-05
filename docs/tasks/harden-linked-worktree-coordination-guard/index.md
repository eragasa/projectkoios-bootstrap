# Harden the coordination guard for linked worktrees

## Status

Deferred. The failure and desired boundary are recorded, but implementation is
not a current Bootstrap priority. There is no current action. Reconsideration
requires explicit operator reprioritization rather than an inferred future
condition.

## Ask

Allow exact, explicitly cwd-scoped pi-intercom delivery to a named session in a
linked Git worktree without weakening repository identity checks, and limit one
operator request to one selected remote recipient.

The current extension compares the session repository name with the final path
component of `cwd`. That works for a primary checkout such as
`/repos/projectkoios-bootstrap` but rejects a linked worktree such as
`/worktrees/projectkoios-bootstrap/repository-identity-topology`, even when Git
and pi-intercom identify it as the same repository.

## Scope

- Preserve the exact `<repository>:<task>` session-name requirement.
- Preserve the explicit absolute `cwd` requirement and block automatic
  pi-intercom pane spawning.
- Derive repository identity from bounded canonical Git evidence or another
  reviewed repository-identity contract rather than `basename(cwd)`.
- Accept primary checkouts and linked worktrees belonging to the named
  repository.
- Fail closed when repository identity is absent, malformed, ambiguous, or
  inconsistent with the session name.
- Bind the first valid `send` or `ask` in one operator request to its exact
  session name and cwd; reject later delivery to a different recipient until
  the next operator request.
- Keep replies, discovery, status, cancellation, and other non-delivery actions
  outside the recipient-selection restriction.

## Validation

- A primary checkout whose basename matches the repository remains accepted.
- A linked worktree whose basename is a task or branch label is accepted when
  canonical Git evidence identifies the named repository.
- A cwd belonging to another repository remains blocked.
- The first recipient and repeated contact with that recipient are accepted.
- A second recipient in the same operator request is blocked.
- A new operator request resets the selected recipient.
- Invalid names, relative cwd values, and automatic pane spawning remain
  blocked.
- Tests exercise the actual Pi extension registration handlers as well as pure
  validation behavior.

## Boundaries

Do not create a repository registry, role system, workflow engine, daemon,
runtime database, or automatic routing fallback. Do not open, close, or rename
sessions. Do not treat recipient selection as mutation authority or task
ownership. Do not merge the retained historical feature branch directly; any
future implementation must be ported onto then-current `master` and validated
against the current Pi extension API.
