# Prevent duplicate named repository sessions

## Ask

Before creating a repository tab, reject an already-active exact
`<repository>:<task>` identity in the current Herdr workspace.

## Scope

- Use current live Herdr evidence rather than a repository-owned registry.
- Match the exact session or tab label and, where available, its canonical cwd.
- Perform the check before `herdr tab create`.
- Return enough existing tab or pane identity for the operator to focus or reuse
  it manually.
- Document the remaining race between the observation and tab creation.

## Validation

- An exact active duplicate creates no tab.
- Different tasks, repositories, and workspaces are not rejected accidentally.
- Malformed or ambiguous Herdr evidence fails closed.
- Existing successful launch and partial-failure behavior remains intact.

## Boundaries

Do not create a persistent session registry, automatically attach to another
session, close duplicate tabs, or send intercom messages.
