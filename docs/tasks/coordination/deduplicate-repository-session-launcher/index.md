# Deduplicate the repository-session launcher

## Status

Complete. `scripts/open-repository-session` is a thin executable wrapper that
loads the coordination entry point from the repository's `python/src/` source
root. Repository policy has one implementation in
`projectkoios.bootstrap.coordination.repository.session`; Herdr command behavior
has one implementation in `projectkoios.bootstrap.integrations.herdr.session.launch`.

## Ask

Keep one importable implementation of repository-session policy and one Herdr
integration boundary behind `scripts/open-repository-session` as a thin
executable wrapper.

## Scope

- Preserve the current CLI arguments, JSON output, exit codes, and error text
  unless a correction is explicitly justified.
- Let the wrapper resolve the repository root, add `python/src/` to `sys.path`,
  and call the module's `main` function.
- Keep repository validation and launch composition in the coordination module.
- Keep Herdr environment, command, and response behavior in the integration
  module.

## Validation

- Existing repository-session tests pass with wrapper-specific coverage.
- The script and installed entry point use the same importable implementation.
- No launcher classes or parsing functions are duplicated in `scripts/`.

## Boundaries

Do not introduce a launcher framework, plugin system, session registry, or new
runtime state.
