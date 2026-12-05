# Refresh candidate lifecycle labels

## Status

Complete. The review promoted coordinator startup and named repository sessions
to `Repeated` and retained the Herdr continuity and project-preservation
inspection candidates at `Candidate`.

## Priority

None. The evidence reconciliation is complete.

## Ask

Review the coordinator startup, named repository-session, Herdr continuity, and
repository-preservation candidates against their actual repeated-use and test
evidence. Update lifecycle labels that still describe them as first-use
observations when that description is no longer accurate.

## Scope

- Evaluate each candidate independently against the lifecycle in
  `docs/harness-incubation.md`.
- Cite tracked tests and bounded real uses that support `repeated` or
  `validated` status.
- Preserve limitations, owner boundaries, and extraction criteria.
- Leave status unchanged where evidence is insufficient.

## Review result

- Coordinator startup is `Repeated`: the version-preflight, prompt-shortening,
  and typed-coordinator changes independently exercised the same startup
  boundary, with mapped tests for planning, preflight, invocation, and process
  replacement.
- Named repository sessions are `Repeated`: duplicate prevention, dry-run
  planning, and launcher consolidation independently exercised the same naming
  and launch boundary, with mapped launcher and guard tests.
- Herdr continuity remains `Candidate`: one observed pane-closure failure and
  deterministic fake-CLI tests do not establish independent recurrence or live
  recovery validation.
- Project-preservation inspection remains `Candidate`: its first recorded
  cross-repository cleanup use and deterministic repository fixtures do not
  establish an independent second use.

## Validation

- Every changed lifecycle label names the evidence supporting it.
- Documentation does not imply release, deployment, generic-tool extraction, or
  additional mutation authority.
- Cross-links and lifecycle terminology remain consistent.

## Boundaries

This is evidence reconciliation, not a new approval process. Do not create a
lifecycle database, status service, or retrospective task archive.
