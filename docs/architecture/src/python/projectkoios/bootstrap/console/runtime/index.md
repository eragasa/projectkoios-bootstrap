# Module `projectkoios.bootstrap.console.runtime`

**Status:** Current

## Responsibility

The module implements the installed `projectkoios-bootstrap console start` and
`projectkoios-bootstrap console stop` commands. It locates the owning checkout,
validates loopback configuration, builds the TypeScript workspace, launches the
direct Node server, verifies health, and stops only the token-matched process.

## Public contracts

- [`ControlConsoleRuntime`](ControlConsoleRuntime/)
- `ControlConsoleProcess` — validated disposable PID, token, repository, and URL
  identity serialized beneath the operating-system temporary directory.
- `ControlConsoleRuntimeError` — bounded operator-facing failure.
- `main()` — argparse entry point registered by `python/pyproject.toml`.

## Failures

The command fails before launch when repository markers, Node, npm, installed
TypeScript dependencies, configuration, build output, or loopback availability
are invalid. Stop refuses malformed state, another repository, PID reuse, or a
nonmatching live process. It never escalates to an unbounded kill.

## Source and tests

- Source: `python/src/projectkoios/bootstrap/console/runtime.py`
- Tests:
  `python/tests/projectkoios/bootstrap/console/test__ControlConsoleRuntime.py`
