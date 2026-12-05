# Package `projectkoios.bootstrap.console`

**Status:** Current

## Responsibility

The package owns bounded operator process control for the repository-local
OpenUI console. It does not own task parsing, OpenUI generation, browser
rendering, system service installation, or persistent runtime state.

## Public modules

- [`runtime`](runtime/) — command parsing, disposable process identity, start,
  health verification, and stop behavior.

## Source and tests

- Source: `python/src/projectkoios/bootstrap/console/`
- Tests: `python/tests/projectkoios/bootstrap/console/`
