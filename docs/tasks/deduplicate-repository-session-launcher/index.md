# Deduplicate the repository-session launcher

## Status

Closed with no implementation change required. The executable path
`scripts/open-repository-session` is already a tracked symbolic link to
`python/projectkoios/bootstrap/harness/repository_session.py`, so there is only
one implementation. The existing executable-help test exercises that linked
entry point.

## Ask

Confirm that
`python/projectkoios/bootstrap/harness/repository_session.py` is the single
implementation of repository-session launching and remove any duplicated
launcher implementation if one exists.

## Scope

- Preserve the current CLI arguments, JSON output, exit codes, and error text
  unless a correction is explicitly justified.
- Preserve the tracked symbolic link while it remains portable for supported
  development environments.
- Keep all validation and Herdr interaction in the importable module.

## Validation

- Existing repository-session tests pass unchanged.
- Git records `scripts/open-repository-session` as a symbolic link to the
  importable module.
- No launcher classes or parsing functions are duplicated in `scripts/`.

## Boundaries

Do not introduce a launcher framework, plugin system, session registry, or new
runtime state.
