# Add control-console start and stop commands

## Status

Complete. The installed `projectkoios-bootstrap` command now starts and stops
one bounded local control-console process.

## Priority

None. The requested operator commands are implemented.

## Ask

Provide these exact command forms from an installed Bootstrap Python
environment:

```bash
projectkoios-bootstrap console start
projectkoios-bootstrap console stop
```

## Outcome

`console start` builds the reviewed TypeScript workspace, launches the direct
Node server on configured loopback, verifies the project endpoint, and returns
the URL and bounded log path. A repeated start is idempotent when the recorded
process identity still matches.

`console stop` validates the recorded PID against an unpredictable command-line
token before sending `SIGTERM`. It does not kill an unrecognized process and
removes stale state when the recorded PID no longer exists.

## Runtime boundary

The command writes only disposable process identity and one per-run log beneath the
operating-system temporary directory. It stores no task state, transcript,
preview, provider response, credential, checkpoint, or work queue. It does not
install dependencies, bind remotely, configure autostart, or create a system
service.

## Validation

- Exact process records round-trip through validated JSON.
- Repository discovery is bounded by reviewed repository markers.
- Start uses the direct built Node server and an isolated process session.
- An unmanaged listener, missing dependency tree, failed build, and failed
  health check stop visibly.
- Stop removes stale state and rejects PID reuse or another live process.
- Python tests, Ruff, formatting, Mypy, TypeScript validation, production build,
  command-level start/stop smoke testing, and staged-snapshot verification pass.
