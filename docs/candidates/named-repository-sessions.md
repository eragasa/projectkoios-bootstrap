# Named repository sessions

## Lifecycle

**Repeated.** Subsequent bounded work independently exercised the same named
session mechanics through [exact duplicate
rejection](../tasks/coordination/prevent-duplicate-session-names/),
[deterministic dry-run
planning](../tasks/coordination/repository-session-dry-run/), and
[consolidation behind one
implementation](../tasks/coordination/deduplicate-repository-session-launcher/).
Tracked `test__RepositorySessionLauncher__*` and coordination-guard tests cover
the normal, duplicate, malformed-evidence, and partial-failure paths. This
evidence supports repeated Project Koios use, while the tab-creation race and
the need for separate live Pi and pi-intercom registration evidence keep the
candidate below `Validated` and local to this bootstrap harness.

## Purpose

Cross-repository messages need an unambiguous live destination. An unnamed Pi
process receives a runtime fallback alias that does not express either its
repository or task. This candidate makes identity explicit at tab creation
without adding a session registry or durable orchestration state.

`scripts/open-repository-session` accepts one absolute Git worktree root and one
lowercase kebab-case task slug. From a Herdr-managed coordinator pane, it first
lists tabs in the inherited workspace. If the exact deterministic label already
exists, it resolves that tab's pane evidence and stops. Otherwise it asks Herdr
to create the labeled tab and then runs the resolved Pi executable in its root
pane as:

```text
pi --name <repository-directory-name>:<task-slug>
```

Example:

```bash
./scripts/open-repository-session \
  --repository-root /absolute/path/to/projectkoios-ingestion \
  --task domain-packages
```

Inspect the same validated launch without creating a tab or starting Pi:

```bash
./scripts/open-repository-session \
  --repository-root /absolute/path/to/projectkoios-ingestion \
  --task domain-packages \
  --dry-run
```

The dry-run document is explicitly a schema-versioned `plan`. It contains the
canonical cwd, task, exact session name, focus choice, workspace, resolved
executables, and exact proposed `herdr tab create` argv. It contains no invented
tab or pane IDs. Planning still reads current tab and pane evidence so an exact
duplicate fails before JSON is emitted.

A live command emits deterministic JSON containing the canonical repository
root, task, session name, tab and root-pane IDs, and exact Herdr and Pi
executables. It does not send
a message. After the named session registers, coordination uses pi-intercom with
both its exact name and canonical cwd.

## Placement

Project Koios repository policy is implemented in
`projectkoios.bootstrap.coordination.repository.session`. Canonical local Git
worktree identity belongs to
`projectkoios.bootstrap.integrations.git.worktree.base`. Herdr
environment selection, version evidence, tab and pane commands, and CLI
response validation belong to
`projectkoios.bootstrap.integrations.herdr.session.launch`.

The split prevents Project Koios task and `AGENTS.md` policy from becoming part
of the Herdr adapter while keeping external command authority out of the
coordination layer. Package `__init__.py` files do not re-export these classes;
callers import the owning modules directly.

## Guard

The project extension `.pi/extensions/coordination-guard.js` blocks intercom
`send` and `ask` calls unless `cwd` is absolute, `to` has the exact
`<repository>:<task>` form, and the repository name agrees with the cwd's final
component. This also excludes unnamed runtime fallback aliases. The guard
blocks `openProjectPaneIfMissing`; that external path currently launches bare
Pi and would bypass deterministic naming. Other intercom actions are unchanged.

The guard is deliberately small. It is not an authorization service, task
tracker, repository registry, message filter, or replacement for pi-intercom.

## Safety and stop behavior

The launcher fails before tab creation when:

- it is not running under Herdr;
- required Herdr binary, pane, tab, workspace, or socket environment evidence
  is missing, or `HERDR_BIN_PATH` is relative;
- the inherited Herdr executable cannot report the exact reviewed `0.9.5`
  baseline;
- Pi cannot be resolved;
- the repository root is relative, missing, not a Git worktree, or lacks
  `AGENTS.md`; or
- the task slug or repository directory name cannot form the bounded session
  name;
- current-workspace tab or pane evidence is malformed or ambiguous; or
- the exact `<repository>:<task>` tab label already exists in that workspace.

A duplicate error reports the existing tab, panes, and available cwd evidence.
It validates the tab and root-pane IDs returned by Herdr before invoking
`pane run`. Commands are passed as argument vectors without a shell. If
`pane run` fails after successful tab creation, the command reports the exact
new tab and pane and leaves them intact; it does not silently close or
repurpose them.

The launcher does not inspect other repositories or workspaces, list intercom
sessions, send messages, close panes, install dependencies, write runtime state,
or contact a remote.

## Validation and limits

Python tests cover exact Herdr version, tab-list, pane-list, tab-create, and
pane-run arguments, deterministic naming, focus behavior, environment and
repository preflight, exact duplicate rejection, malformed evidence, bounded
failures, preservation of a tab after run failure, dry-run byte stability,
absence of dry-run mutations, and parity between plan and live input failures.
A Node test exercises the actual Pi extension policy and registration handler.
The pytest suite invokes that test when Node is available.

The duplicate observation and tab creation are separate Herdr commands. Another
caller can create the same label between them; no persistent registry or atomic
reservation is added. The command establishes the name passed to Pi, but does
not prove that Pi loaded successfully or that pi-intercom registered. The first
scoped `list-cwd` and subsequent `send` or `ask` provide that live evidence.
Automatic spawning can be reconsidered only after upstream intercom supports
and verifies an explicit session name plus equivalent inspectable preflight.
Bootstrap does not maintain a fork of fast-moving pi-intercom; the local
launcher remains a narrow policy shim and should be retired rather than copied
when upstream behavior becomes sufficient.
