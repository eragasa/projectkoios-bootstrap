# Shorten the coordinator startup prompt

## Status

Complete. The injected prompt now contains startup checks and critical safety
boundaries only, falling from 444 to 190 words. Durable assignment,
deferred-finding, script-reuse, ownership, and completion policy remains in
`AGENTS.md`. Tests cover the required safety boundaries, prompt-size bound, and
unchanged Pi argument ordering.

## Ask

Reduce the injected coordinator prompt to startup-specific checks and critical
safety rules. Keep durable operating policy in `AGENTS.md`,
`maps/repositories.md`, and the candidate documentation.

## Scope

Retain explicit instructions to:

- read the repository instructions and map;
- verify Herdr and intercom independently;
- use exact named sessions and explicit cwd values;
- preserve owner routing and one writer per repository;
- distinguish client detach from pane or server termination; and
- obtain operator authority before mutation, delegation, or issue creation.

Remove repeated prose that is already authoritative in tracked documentation or
can be followed by reading those files.

## Validation

- Prompt construction remains deterministic.
- Tests assert the required safety boundaries rather than exact paragraph
  formatting.
- Startup behavior and Pi argument ordering remain unchanged.
- The resulting prompt is materially shorter than the current prompt.

## Boundaries

Do not hide required policy in untracked state, dynamically synthesize policy,
or remove a safety boundary merely to reduce token count.
