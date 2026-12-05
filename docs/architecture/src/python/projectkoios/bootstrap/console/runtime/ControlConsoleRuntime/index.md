# `ControlConsoleRuntime`

**Status:** Current

## Contract

`ControlConsoleRuntime` manages at most one token-identified control-console
process for one canonical Bootstrap checkout. `from_cwd()` walks only existing
parents until it finds the reviewed repository and console-configuration
markers.

`start()` is idempotent for a matching live process. Otherwise it rejects an
unmanaged listener, resolves Node and npm, requires the existing TypeScript
dependency tree, runs the production build, starts the direct Node module in a
new process session, writes an atomic mode-`0600` runtime record, and waits for
the typed project endpoint. A failed health check terminates the new process and
removes its record.

`stop()` treats absent state as already stopped and removes a stale record when
the PID is gone. For a live PID it requires the unpredictable token to remain in
the process command before sending `SIGTERM`. It waits for bounded normal
termination and refuses to kill another or unverified process.

## State boundary

The runtime record and log live beneath the operating-system temporary
directory under a repository-identity digest. They contain no task documents,
OpenUI responses, transcripts, credentials, or provider content. Normal stop
removes the record; logs remain available for bounded diagnosis.

## Evidence

- Source: `python/src/projectkoios/bootstrap/console/runtime.py`
- Tests:
  `python/tests/projectkoios/bootstrap/console/test__ControlConsoleRuntime.py`
- Command task: `docs/tasks/control-console-runtime/index.md`
