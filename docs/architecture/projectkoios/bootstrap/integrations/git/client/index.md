<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/git/client/index.json. -->

# projectkoios.bootstrap.integrations.git.client

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/git/client/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/git/client/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/git/client/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.git-client`
- Architecture version: `0.1.0`
- Status: **Accepted**
- Source SHA-256: `6a71b339f70116bcc5a6ae78f60760fba3f3e19a72af838f00e76425e8e1b201`

## Implementation source

`python/src/projectkoios/bootstrap/integrations/git/client.py`

## Responsibility

`GitClient` is the external-application integration for bounded local Git commands. It owns process invocation, environment sanitation, timeout handling, accepted exit statuses, and byte-oriented output capture. It does not select a repository, decide whether a mutation is authorized, or interpret repository policy.

The client is an `Integration` because it adapts the installed Git executable. Repository behavior built on its results belongs under `projectkoios.bootstrap.repository`, `branch`, or `worktree`.

## Command algorithm

For each command, `run()`:

1. starts with the fixed deterministic Git configuration used by Bootstrap;
2. appends caller-supplied per-command configuration;
3. adds `-C <repository>` only when a repository path is supplied;
4. sanitizes the child environment;
5. invokes Git with captured output and the configured timeout; and
6. accepts only the explicitly allowed exit statuses.

The sanitized environment removes Git repository redirection, dynamic config, and tracing variables. It disables terminal prompting and lazy object fetching. Read-only clients may also disable optional locks; mutation clients may preserve global configuration so normal credentials remain available.

## Scalar parsing helpers

`decode()` requires strict UTF-8, and `one_line()` removes only trailing newline bytes before decoding. Structured Git worktree porcelain is owned separately by `integrations.git.worktree.porcelain`.

## Failures and side effects

`GitCommandError` reports bounded operation context when Git cannot start, times out, returns an unaccepted status, or emits invalid evidence. A command may still mutate Git when its caller supplies a mutating subcommand; the client itself does not grant or infer that authority.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/test__GitClient.py`
