# Add a Herdr version preflight

## Status

Complete. Coordinator startup and repository-session opening now share one
bounded version observation and stop before Pi execution or tab creation when
the inherited executable does not report the reviewed baseline.

## Ask

Fail before Pi startup or Herdr tab creation when the inherited Herdr executable
does not report the reviewed documentation baseline.

## Scope

- Use `HERDR_BIN_PATH` and the baseline already defined in
  `integrations/herdr/references.py`.
- Execute a bounded `herdr --version` observation with injected command-running
  behavior for tests.
- Reject command failure, timeout, malformed output, or a version different from
  the reviewed baseline.
- Apply the observation to both coordinator startup and repository-session
  opening without making the side-effect-free planning contracts perform hidden
  mutation.

## Validation

- Exact baseline, mismatched version, malformed output, timeout, and executable
  failure are tested.
- A failed check invokes neither Pi nor `herdr tab create`.
- Human-readable errors include expected and observed versions without exposing
  unrelated environment values.

## Boundaries

Do not download Herdr, update it automatically, contact the network, or turn the
baseline into a broad dependency manager.
