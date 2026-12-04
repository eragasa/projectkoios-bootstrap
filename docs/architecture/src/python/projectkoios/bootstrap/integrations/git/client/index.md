# `projectkoios.bootstrap.integrations.git.client`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/integrations/git/client.py`

## Responsibility

`GitClient` is the external-application integration for bounded local Git
commands. It owns process invocation, environment sanitation, timeout handling,
accepted exit statuses, and byte-oriented output capture. It does not select a
repository, decide whether a mutation is authorized, or interpret repository
policy.

The client is an `Integration` because it adapts the installed Git executable.
Repository behavior built on its results belongs under
`projectkoios.bootstrap.repository`, `branch`, or `worktree`.

## Command algorithm

For each command, `run()`:

1. starts with the fixed deterministic Git configuration used by Bootstrap;
2. appends caller-supplied per-command configuration;
3. adds `-C <repository>` only when a repository path is supplied;
4. sanitizes the child environment;
5. invokes Git with captured output and the configured timeout; and
6. accepts only the explicitly allowed exit statuses.

The sanitized environment removes Git repository redirection, dynamic config,
and tracing variables. It disables terminal prompting and lazy object fetching.
Read-only clients may also disable optional locks; mutation clients may preserve
global configuration so normal credentials remain available.

## Parsing helpers

`parse_worktree_records()` parses NUL-delimited `git worktree list --porcelain`
records and rejects duplicate fields or an empty record set. `decode()` requires
strict UTF-8. `one_line()` removes only trailing newline bytes before decoding.

## Failures and side effects

`GitCommandError` reports bounded operation context when Git cannot start,
times out, returns an unaccepted status, or emits invalid evidence. A command
may still mutate Git when its caller supplies a mutating subcommand; the client
itself does not grant or infer that authority.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/test__GitClient.py`
- `python/tests/projectkoios/bootstrap/integrations/git/test__parse_worktree_records.py`
