# Project Koios Bootstrap

A minimal coordination and tool-extraction entry point for Project Koios.
It coordinates work spanning owner repositories and turns bounded,
operator-provided source drops into reviewable reusable-tool candidates. It
owns no product code, product architecture, live workflow state, or persistent
orchestration system.

## Start

Local static intake analysis and single-repository candidate extraction can run
in an ordinary Pi session:

```bash
cd path/to/projectkoios-bootstrap
pi
```

For multi-repository execution, follow the upstream
[Herdr quick start](https://herdr.dev/docs/quick-start/) and start Pi from a
Herdr-managed pane:

```bash
cd path/to/projectkoios-bootstrap
herdr
```

Inside the managed pane, start the named coordination session with:

```bash
./scripts/start-coordinator
```

The launcher verifies that it inherited `HERDR_ENV=1`, requires the inherited
Herdr executable to report the reviewed `0.9.5` baseline, starts Pi from this
repository, and supplies a bounded coordination startup prompt. Its behavior
lives in the tested
[coordinator startup candidate](docs/candidates/coordinator-startup.md).
After Pi starts, inspect the live session and its native Pi session evidence
with:

```bash
./scripts/inspect-herdr-session
```

The read-only
[Herdr session-continuity candidate](docs/candidates/herdr-session-continuity.md)
is pinned to the installed and reviewed Herdr `0.9.5` behavior. Detach the
Herdr **client** with `Ctrl-b`, then `q`; reattach with `herdr` or the exact
absolute reattach argv in the inspector output. Do not use pane,
tab, workspace, or server close commands as substitutes for client detach:
they end affected pane processes. See Herdr's official
[quick start](https://herdr.dev/docs/quick-start/),
[persistence guide](https://herdr.dev/docs/persistence-remote/),
[session-state guide](https://herdr.dev/docs/session-state/),
[CLI reference](https://herdr.dev/docs/cli-reference/), and
[integration guide](https://herdr.dev/docs/integrations/).
Additional Pi arguments are forwarded as explicit operator overrides, for
example `./scripts/start-coordinator --model sonnet:high`; options that change
Pi's mode may also change the interactive startup behavior. The launcher
rejects a caller-provided `--` terminator because it supplies that boundary
after its fixed options. The default session name is
`projectkoios-bootstrap:coordination`. `PROJECTKOIOS_COORDINATOR_NAME` may
override it only with another `<repository>:<task>` name whose repository
component matches the bootstrap root. Pane context cannot be added to an
already-running Pi process.

## Local Pi/OpenUI control console

New Bootstrap task and architecture records use the configured Project Koios
structured-document families. Authoritative JSON lives under `specs/json` and
generated Markdown lives under `docs`. Check or regenerate it with:

```bash
./scripts/render-documents --family Tasks --all --check
./scripts/render-documents --family Architecture --all --check
./scripts/verify-architecture-topology
```

The topology check statically rejects obsolete language-first paths, duplicate
architecture authority, unsupported concern names, missing parent records,
empty overlays, incorrect or missing generated mirrors, and broken
repository-relative links. It imports no documented implementation modules and
changes no repository state.

After installing the Bootstrap Python package and the reviewed TypeScript
workspace dependencies, start the loopback console with:

```bash
projectkoios-bootstrap console start
```

Open <http://127.0.0.1:4320/> to inspect Python-produced authoritative task
nodes, explicit dependencies, collaborators, current repository evidence, and
coordination risks. FastAPI also exposes a digest-guarded task-edit contract
that validates mothership semantics, renders generated Markdown, and returns
bounded Git review evidence without staging or committing. Use **Open adaptive preview**, then **Generate preview**, to create the
no-tool Pi/OpenUI view. The **Pi session** view creates or resumes one
browser-owned Pi-native session, projects its active branch, streams bounded
events, and supports explicit abort without storing a second transcript. The
minimal TypeScript peer exposes only Python-enabled proxy definitions. The
reviewed repository tool set provides bounded text read, literal search,
digest-guarded exact edit and create-or-replace, Git status, and explicit-path
Git diff through cancellable Python callbacks. Each Bootstrap console instance
selects and bounds that reviewed tool set in its own strict nested
`repository_tools`
configuration section without making containment or Git safety invariants
configurable. Generic cross-repository reuse remains a future separately owned
extraction seam. The tool set grants no shell, network, commit,
push, fetch, branch, remote, worktree, or arbitrary subprocess authority. Stop
the exact managed process with:

```bash
projectkoios-bootstrap console stop
```

The commands build from tracked source, install nothing, create no autostart or
system service, and retain only disposable PID identity and a per-run log beneath
the operating-system temporary directory.

## Operating model

1. Read the [repository map](maps/repositories.md).
2. Use `pi-intercom list-cwd` with an explicit authorized repository root.
3. Before a next-task or missing-task claim, duplicate-task creation, or owner
   reroute, run `./scripts/task-context` with the exact owner repository,
   selected linked worktree, `docs/tasks` path, artifact-root disposition, and
   session name. Retain its `task_context_id` in handoffs and compacted
   summaries.
4. Distinguish local intake/tool extraction from owner-repository execution.
5. Use one visible Herdr-hosted Pi session per active repository when work spans
   repositories.
6. Open each repository session from the coordinator with an explicit root and
   task slug:

   ```bash
   ./scripts/open-repository-session \
     --repository-root /absolute/path/to/projectkoios-component \
     --task bounded-task \
     --dry-run

   ./scripts/open-repository-session \
     --repository-root /absolute/path/to/projectkoios-component \
     --task bounded-task
   ```

   Dry-run performs the same preflight and duplicate check, then emits the
   canonical cwd, exact session identity, focus choice, resolved executables,
   and planned `herdr tab create` argv without creating a tab or starting Pi.
   The live launcher rejects an exact active session label in the inherited Herdr
   workspace, then asks Herdr to create a labeled tab and runs Pi in its root
   pane as the deterministic session name
   `projectkoios-component:bounded-task`. Automatic project-pane
   spawning through pi-intercom is blocked in this repository. Every intercom
   send or ask must include both that exact name and the repository cwd.
7. Keep product implementation, validation, and Git history in the owning
   repository.
8. Record cross-repository architecture in `projectkoios`.

## Repository evidence tools

The repository provides bounded command-line helpers for recurring Git and
session-evidence operations:

```bash
./scripts/open-repository-session --help
./scripts/task-context --help
./scripts/inspect-herdr-session
./scripts/inspect-project-preservation \
  /absolute/path/to/repository-a \
  /absolute/path/to/repository-b
./scripts/inventory-git-worktrees /absolute/path/to/repository
./scripts/summarize-project-worktrees \
  /absolute/path/to/repository-a \
  /absolute/path/to/repository-b
./scripts/migrate-default-branch --help
./scripts/verify-architecture-topology --help
./scripts/verify-python-test-layout --help
./scripts/verify-staged-snapshot \
  --repository "$PWD" \
  --python "$PWD/python/.venv/bin/python"
```

The task-context command launches a lifecycle-bound TypeScript bridge peer that
uses the pinned `@projectkoios/pi-git` integration and pi-intercom to collect
neutral evidence from every linked worktree's `docs/tasks` records and the live
session roster. A pure Python boundary validates that supplied evidence and
composes the canonical registry and pointer. The versioned, bounded
`Content-Length` JSON-RPC channel supports explicit bidirectional operations,
timeouts, cancellation, and shutdown; it is not browser-accessible or a daemon.
Task scanning separately bounds each record, total physical reads, distinct
content, and emitted file count, so repeated content across many linked
worktrees does not consume the logical-content allowance while physical
scanning remains bounded. With `--require-verified`, the command fails closed
unless the selected repository, worktree, branch, HEAD, task path, artifact
root, owner, and session/CWD are exact. The registry is a read-only derived
snapshot, not a persistent task database or work queue.

The preservation command emits deterministic path-level status, local remote
reachability, and preservation signals across an explicit repository set. Its
[documented candidate contract](docs/candidates/project-preservation-inspection.md)
does not interpret content or authorize cleanup. The inventory command emits
complete evidence for one repository. The summary command emits deterministic
factual counts across an explicit repository set; it does not assess deletion,
GitHub, or migration safety. Mutation decisions remain with the applicable
operation-specific preflight. The staged-snapshot command validates the exact
Git index rather than unrelated working-tree changes.

## Drop-to-tool workflow

Place local source material under:

```text
python/src/projectkoios/bootstrap/development/<topic>/intake/
```

Raw intake directories are ignored by Git. A drop is treated as observational
source material, not as a complete patch or code to merge. Pi first performs a
bounded static inspection, identifies reusable behavior, then implements the
smallest candidate with sanitized fixtures, deterministic tests, limitations,
and an explicit future owner. Product behavior is routed to its component
repository rather than retained here.

The bounded [Python intake analysis candidate](docs/candidates/python-intake-analysis.md)
provides the first reusable helper for this workflow. It inventories dropped
Python trees, extracts dependency and test facts, plans validation, and can
compare a declared patch relationship without importing or executing intake
code.

The validated
[offline artifact archive candidate](docs/candidates/offline-artifact-archive.md)
applies a repository-owned declarative selection policy, verifies staging
against exact Git evidence, creates a deterministic external tar bundle, and
recovers it into a new identity-checked directory. Source-specific selection,
licensing decisions, uploads, and storage management remain outside that tool.

The tracked harness candidates target Python 3.14. Shared Project Koios
foundations and their declared dependencies are pinned in
`python/pyproject.toml`; Pytest, Ruff, and Mypy are optional development
dependencies. Installing them is an explicit local environment operation, not
part of intake analysis. Run the complete test suite with:

```bash
python3.14 -m pytest -q -c python/pyproject.toml python/tests
```

Pytest also collects the existing `unittest.TestCase` suites, so those tests can
be migrated incrementally.

Every applicable coordinated Python slice also runs the common read-only
[source-mirrored test-layout verification](docs/policy/dev/python/source-mirrored-test-layout.md)
against its exact base and head revisions:

```bash
./scripts/verify-python-test-layout \
  --repository /absolute/path/to/owner-repository \
  --base-ref <exact-base-ref> \
  --head-ref <exact-head-ref> \
  --source-root python/src \
  --test-root python/tests
```

The command checks only added, copied, or renamed-to paths, imports no owner
code, and does not force migration of modified legacy tests. Repositories with
another accepted package layout supply their actual source and test roots.

See the [configuration guide](docs/userguide/configuration/) for language and
application setup, [AGENTS.md](AGENTS.md) for operating rules, and the
[harness-incubation policy](docs/harness-incubation.md) for candidate
boundaries. Git, GitHub, and owner repositories remain the durable record.
