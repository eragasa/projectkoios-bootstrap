# Bootstrap continuous-integration policy

## Scope

This policy governs repository-owned pull-request and default-branch checks for
`projectkoios-bootstrap`. It applies to tracked GitHub Actions workflows,
required status-check identities, clean dependency installation, deterministic
repository validation, and later default-branch enforcement. It does not create
a cross-repository CI framework or replace the Python, TypeScript, document,
browser, runtime-smoke, staged-snapshot, or owner-review contracts that each
check invokes.

Architecture and task records are reviewed before workflow implementation. The
architecture-only slice may add this policy and its authoritative documents but
must not add `.github/workflows`, change GitHub repository settings, or claim
that required checks are active.

## Authority and events

Bootstrap owns its workflow composition, job boundaries, repository-specific
commands, and GitHub settings. GitHub remains the external execution host.
Tracked workflows are automation, not an authority over task status, document
acceptance, release, deployment, publication, or protected operations.

The first implementation targets pull requests into `master` and pushes to
`master`. It may declare `merge_group` so the same graph is ready if a merge
queue is separately adopted. It must not use `pull_request_target`, execute a
workflow from a privileged base context against untrusted pull-request code, or
receive a deployment, package, release, or identity-token permission.

Every run verifies that the checkout HEAD is the exact event head identity.
Diff-sensitive checks use the event's exact base and head commit identities,
not a mutable branch name or a primary-checkout assumption. Superseded runs for
the same pull request may be cancelled. A default-branch run must not be
cancelled by an unrelated run.

## Stable required-check graph

The initial workflow name is `Bootstrap CI`. It exposes these fixed job names
and eventual required status-check contexts:

| Job | Required ruleset context | Responsibility |
| --- | --- | --- |
| `bootstrap-ci-documents` | `bootstrap-ci-documents` | Generated documents, configuration schemas, architecture topology, tracked shell syntax, and Git whitespace evidence. |
| `bootstrap-ci-python` | `bootstrap-ci-python` | Python tests, Ruff lint and formatting, MyPy, and exact-base/head source-mirrored test-layout validation. |
| `bootstrap-ci-typescript` | `bootstrap-ci-typescript` | Clean-lockfile installation, unit and application tests, lint, type checking, and production builds. |
| `bootstrap-ci-browser-e2e` | `bootstrap-ci-browser-e2e` | The deterministic real-Chrome FastAPI, browser, Pi-peer, containment, mutation-fixture, responsive, and cleanup audit. |
| `bootstrap-ci-runtime-smoke` | `bootstrap-ci-runtime-smoke` | The installed production start, stop, restart, Pi-native session list/resume, and no-provider-prompt lifecycle smoke. |

GitHub's pull-request interface groups these jobs under the workflow, for
example `Bootstrap CI / bootstrap-ci-documents`, but a branch ruleset identifies
an ordinary workflow check by its job name alone and does not distinguish the
workflow, matrix, or event that produced it. Each required job name is therefore
repository-specific and must not be reused by another workflow. The graph is
fixed rather than path-filtered. Every pull request reports every job context so
a ruleset cannot mistake an absent conditional job for successful evidence. A
job may share a reviewed setup pattern, but it must run in its own fresh
GitHub-hosted runner and must not consume unverified build or test output from
another job.

Changing a required job name is a compatibility change. Update the tracked
workflow and observe the replacement context on a pull request and on `master`
before separately changing the ruleset. When the ruleset is activated, each
required check uses the observed GitHub Actions application as its expected
source rather than accepting the context from any source.

## Check contracts

### Documents

The documents job installs the reviewed Python project environment and runs:

- control-console configuration-schema verification;
- Tasks and Architecture rendering in check mode;
- Bootstrap architecture-topology verification;
- syntax validation for every tracked `#!/bin/sh` file;
- `git diff --check` for the exact pull-request range where applicable; and
- a final clean-worktree check proving that verification did not rewrite
  tracked files.

The local staged-snapshot verifier remains a separate exact-index pre-commit
contract. CI validates the checked-out event commit and must not pretend that a
GitHub checkout is a developer's staged index.

### Python

The Python job runs the repository's complete Pytest, Ruff check, Ruff format
check, and MyPy commands from `python/pyproject.toml`. It also runs
`scripts/verify-python-test-layout` against the event's exact base and head
identities with `python/src` and `python/tests`. A no-applicable-path layout
result is structural evidence only; it does not replace behavioral tests.

### TypeScript

The TypeScript job runs `npm ci` from `typescript/package-lock.json`, then the
tracked tests, lint, type checking, and production build. A mutable advisory
service such as `npm audit` is not one of the initial required status checks;
local dependency review remains applicable, and a future required dependency-
security check needs a separate policy for mutable advisory evidence and Python
parity.

### Browser end to end

The browser job installs the same Python and TypeScript project environments
plus the Playwright-compatible Chrome channel required by the tracked harness.
It runs `npm run test:e2e` with one worker and follows both language-specific
end-to-end policies. Provider and adaptive responses remain deterministic and
no real model provider is contacted. Profiles, traces, screenshots, videos, and
result files remain disposable and are not uploaded by the first workflow.

### Installed runtime smoke

The runtime-smoke job runs `scripts/verify-control-console-runtime-smoke` in a
fresh environment after clean Python and TypeScript installation. It must prove
an exact-HEAD disposable clone, real Pi `SessionManager` JSONL persistence,
managed start/stop/restart, list/resume continuity, `providerPrompted: false`,
cleanup of runtime state, and no surviving managed process.

## Reproducible environments

The workflow implementation pins one reviewed Python 3.14 runtime and one
reviewed Node.js runtime. TypeScript installation uses only `npm ci` and the
tracked lockfile. Before the Python checks become required, the implementation
adds one tracked exact Python CI constraints or lock artifact covering the
project and development environment and installs against it without silently
updating the artifact.

Every external action, including GitHub-maintained actions, is referenced by a
full immutable commit SHA with its reviewed upstream release named in a comment.
The first workflow uses no dependency or build cache. Cache adoption is a later
reviewed optimization because cache keys, restore scope, and untrusted pull-
request behavior are security and reproducibility concerns.

Network access is permitted only for the clean installation of declared public
dependencies and the reviewed browser binary. Test execution itself must not
contact a model provider, deployment target, private package registry, or
application service outside the loopback fixtures created by the checks.

## Security and containment

The workflow and every job use `contents: read` as their maximum GitHub token
permission. Checkout does not persist credentials. The workflow requests no
`id-token`, `actions`, `checks`, `issues`, `packages`, `pull-requests`,
`deployments`, `statuses`, or repository-content write permission and does not
read repository or environment secrets.

Jobs run only on GitHub-hosted runners with explicit timeouts and fail-closed
shell settings. Repository code may mutate only disposable runner content and
the exact temporary clones and runtime directories created by the maintained
tests. It may not commit, push, create or delete remote refs, modify GitHub
settings, publish artifacts or packages, create releases, deploy, or persist a
workflow-owned database.

The workflow uploads no logs, traces, screenshots, session files, browser
profiles, or build artifacts in its first slice. GitHub's bounded job log is the
only retained run output. A future artifact policy must define content,
redaction, retention, and access before uploads are added.

## Default-branch enforcement

Workflow implementation and GitHub ruleset activation are separate operations.
The workflow first lands and demonstrates all five stable checks on a pull
request and on `master`. Only then may a separately authorized GitHub settings
change require those exact status checks from their observed GitHub Actions
source, require the branch to be current with `master`, require pull requests,
require conversation resolution, and block force pushes and branch deletion.

The initial ruleset does not require an approval count because the repository
currently has one operator and must not create an impossible self-approval
gate. Adding approval requirements, a merge queue, bypass actors, or additional
required checks is a later explicit policy decision. Ruleset activation does
not authorize automatic merge.

## Outcomes and evidence limits

A successful check means its tracked commands passed for the exact event
checkout in the declared environment. A setup failure, unavailable dependency,
missing browser, command timeout, cleanup failure, or infrastructure error is a
failure or pending check, not a pass. Required checks are not skipped or
soft-failed.

Passing CI is software evidence only. It does not establish task completion,
document acceptance, operator approval, scientific validity, effect authority,
provider authorization, release readiness, deployment readiness, publication,
or production adoption.
