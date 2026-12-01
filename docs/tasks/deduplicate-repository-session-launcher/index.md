# Deduplicate the repository-session launcher

## Ask

Make
`python/projectkoios/bootstrap/harness/repository_session.py` the single
implementation of repository-session launching. Replace
`scripts/open-repository-session` with a thin executable wrapper, following the
pattern used by `scripts/start-coordinator`.

## Scope

- Preserve the current CLI arguments, JSON output, exit codes, and error text
  unless a correction is explicitly justified.
- Let the wrapper resolve the repository root, add `python/` to `sys.path`, and
  call the module's `main` function.
- Keep all validation and Herdr interaction in the importable module.

## Validation

- Existing repository-session tests pass unchanged or with wrapper-specific
  coverage added.
- The script and installed entry point produce equivalent behavior.
- No launcher classes or parsing functions remain duplicated in `scripts/`.

## Boundaries

Do not introduce a launcher framework, plugin system, session registry, or new
runtime state.
