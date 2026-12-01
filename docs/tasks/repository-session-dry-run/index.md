# Add repository-session dry-run output

## Ask

Add `--dry-run` to `scripts/open-repository-session` so an operator can inspect
the intended session identity and command without creating a Herdr tab or
starting Pi.

## Scope

- Reuse the same repository-root, task, executable, workspace, and environment
  validation as the live path.
- Emit deterministic JSON that is explicitly identified as a plan rather than a
  completed launch.
- Include canonical cwd, task, session name, focus choice, Herdr executable, Pi
  executable, and the planned tab-create arguments.
- Do not invent tab or pane identifiers before Herdr returns them.

## Validation

- Dry-run output is byte-stable for identical inputs.
- Neither `herdr tab create` nor `herdr pane run` is called.
- Invalid inputs fail identically before planning.
- Live behavior remains unchanged when `--dry-run` is absent.

## Boundaries

The dry run is not authorization, proof of future availability, or evidence
that Pi and intercom registration will succeed.
