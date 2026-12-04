# Deduplicate the repository-session launcher

## Status

Complete. `scripts/open-repository-session` is now a thin executable wrapper
that loads the importable module from the repository's `python/src/` source
root.
The module remains the single implementation of validation and Herdr behavior.

## Ask

Make
`python/src/projectkoios/bootstrap/harness/repository_session.py` the single
implementation of repository-session launching. Keep
`scripts/open-repository-session` as a thin executable wrapper.

## Scope

- Preserve the current CLI arguments, JSON output, exit codes, and error text
  unless a correction is explicitly justified.
- Let the wrapper resolve the repository root, add `python/src/` to `sys.path`,
  and call the module's `main` function.
- Keep all validation and Herdr interaction in the importable module.

## Validation

- Existing repository-session tests pass with wrapper-specific coverage.
- The script and installed entry point use the same importable implementation.
- No launcher classes or parsing functions are duplicated in `scripts/`.

## Boundaries

Do not introduce a launcher framework, plugin system, session registry, or new
runtime state.
