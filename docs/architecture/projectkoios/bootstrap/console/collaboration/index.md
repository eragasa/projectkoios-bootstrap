<!-- Generated from specs/json/architecture/projectkoios/bootstrap/console/collaboration/index.json. -->

# Collaboration evidence boundary

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/console/collaboration/index.json`](../../../../../../specs/json/architecture/projectkoios/bootstrap/console/collaboration/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/console/collaboration/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.python.console.collaboration`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `d3fbeb2a83466ab362b0aea1c99873c7b4b21bdea7425849b6b13e5b3eb8efe5`

## Current responsibility

The collaboration component is the parent authority for path-free repository and live Pi-session evidence. Its Python application consumes one immutable RepositoryWorkspaceContext, projects the existing projectkoios.control.collaboration:2 browser contract, and leaves authoritative task state in Git files and conversation state in Pi SessionManager JSONL.

The TypeScript Pi SDK peer no longer reads Git, invokes pi-intercom, matches repository paths, or owns collaboration policy. React continues to receive the unchanged typed transport record from FastAPI.

## Evidence boundary

- Repository branch, HEAD, and dirty evidence use the bounded Python GitClient with repository redirection, tracing, prompting, global configuration, and optional locks disabled.
- The public pi-intercom roster is invoked through a fixed argv-only command with a timeout and execution-time stdout and stderr limits that terminate the isolated child process group immediately on overflow, followed by strict duplicate-key JSON parsing and a fixed observer name.
- Session cwd values are canonicalized server-side and must exactly equal the configured worktree. Browser records contain only opaque workspace identity, public session fields, and an optional explicit task suffix derived from the repository-prefixed session name.
- Human presence, task ownership, completion, review, authorization, and publication are not inferred. Unavailable pi-intercom evidence is represented as a bounded visible state; unavailable Git evidence fails the request without exposing server paths.

## Source and test mapping

- `python/src/projectkoios/bootstrap/console/collaboration.py`
- `python/src/projectkoios/bootstrap/console/app.py`
- `python/src/projectkoios/bootstrap/integrations/process.py`
- `python/src/projectkoios/bootstrap/integrations/git/client.py`
- `python/src/projectkoios/bootstrap/console/server.py`
- `python/tests/projectkoios/bootstrap/console/test__CollaborationApplication.py`
- `python/tests/projectkoios/bootstrap/console/test__ControlConsoleApp.py`
- `python/tests/projectkoios/bootstrap/integrations/git/test__GitClient.py`
- `typescript/src/projectkoios/control/console/contracts/collaboration.ts`
