<!-- Generated from specs/json/architecture/projectkoios/bootstrap/repository/continuous-integration/index.json. -->

# projectkoios.bootstrap.repository.continuous_integration

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/repository/continuous-integration/index.json`](../../../../../../specs/json/architecture/projectkoios/bootstrap/repository/continuous-integration/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/repository/continuous-integration/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.repository.continuous-integration`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `6fc75fa2db222ea614d743a4e6beea5961cf20df24d5f7aa29d580cff4ead058`

## Responsibility

`projectkoios.bootstrap.repository.continuous_integration` owns repository-specific composition of pull-request and default-branch checks for Bootstrap. It maps the repository's maintained Python, TypeScript, document, browser, and runtime-smoke contracts into stable GitHub status checks. It does not become a generic CI framework, a second test-policy authority, a task-status authority, or a release and deployment system.

The normative repository policy is [Bootstrap continuous integration](../../../../../policy/dev/continuous-integration.md). The existing [Python end-to-end](../../../../../policy/dev/python/end-to-end.md), [TypeScript end-to-end](../../../../../policy/dev/typescript/end-to-end.md), and [source-mirrored Python test-layout](../../../../../policy/dev/python/source-mirrored-test-layout.md) policies remain authoritative for their own evidence boundaries.

## Authority boundary

- Bootstrap owns tracked workflow composition, exact repository commands, stable job identities, and proposals for its GitHub repository settings.
- GitHub Actions supplies disposable external execution. A workflow run is evidence, not authority over task completion, document acceptance, operator decisions, releases, deployments, or publication.
- Language and end-to-end policies retain their current owners. The workflow invokes those contracts without weakening blocked, failed, cleanup, containment, or no-provider-call outcomes.
- Workflow implementation, merge, and GitHub ruleset activation are separate reviewed operations. This architecture record authorizes none of them.

## Event and revision identity

The first implementation responds to pull requests targeting `master` and pushes to `master`; it may also declare `merge_group` for later compatible use. It never uses `pull_request_target`. Every job verifies that the checkout is the event's exact head commit. Diff-sensitive checks consume the event's immutable base and head commit identities rather than a mutable branch name, incomplete primary-checkout search, or inferred merge base.

Superseded runs for the same pull request may be cancelled. Default-branch evidence is not cancelled by unrelated work. Every job uses a fresh GitHub-hosted runner, a bounded timeout, and fail-closed shell behavior.

## Stable check topology

One workflow named `Bootstrap CI` exposes a fixed, non-path-filtered graph. GitHub's pull-request interface groups each job under that workflow name, but a branch ruleset identifies an ordinary workflow status by the job name alone and does not distinguish the workflow, matrix, or event that produced it. Each required job name is therefore repository-specific, must not be reused by another workflow, and acts as a compatibility identifier for later ruleset enforcement:

- `bootstrap-ci-documents` (displayed under `Bootstrap CI`): control-console configuration schemas, Tasks and Architecture render checks, architecture topology, tracked shell syntax, exact-range whitespace evidence, and final checkout cleanliness.
- `bootstrap-ci-python` (displayed under `Bootstrap CI`): complete Pytest, Ruff check, Ruff format check, MyPy, and exact-base/head source-mirrored test-layout verification.
- `bootstrap-ci-typescript` (displayed under `Bootstrap CI`): `npm ci`, reusable-library and application tests, lint, type checking, and production builds.
- `bootstrap-ci-browser-e2e` (displayed under `Bootstrap CI`): the tracked one-worker real-Chrome FastAPI, browser, Pi-peer, containment, disposable mutation, responsive, and cleanup audit with deterministic provider replacements.
- `bootstrap-ci-runtime-smoke` (displayed under `Bootstrap CI`): the exact-HEAD installed production lifecycle smoke with real Pi-native session persistence and no provider prompt.

Every pull request reports every job context. The initial graph does not omit jobs through path filters or convert setup, timeout, browser, process-cleanup, or infrastructure failures into success. Changing a required job name requires observing its replacement on a pull request and on `master` before the ruleset is changed. When the ruleset is activated, each required check uses the observed GitHub Actions application as its expected source rather than accepting the context from any source.

## Reproducible setup

- Pin one reviewed Python 3.14 runtime and one reviewed Node.js runtime in the workflow implementation.
- Use `npm ci` with `typescript/package-lock.json`; do not update the lockfile in CI.
- Add and enforce one tracked exact Python CI constraints or lock artifact before the Python-backed checks become required; installation must fail rather than silently refresh it.
- Reference every external action, including GitHub-maintained actions, by a full immutable commit SHA and record its reviewed upstream release in a comment.
- Use no dependency or build cache in the first slice. Cache adoption requires a later review of keys, restore scope, and untrusted pull-request behavior.
- Permit network access only for declared public dependency and compatible Chrome installation. Tests use loopback fixtures and make no model-provider, private-registry, deployment, or application-network call.

## Security and containment

The workflow and every job have at most `contents: read`. Checkout does not persist credentials. No secret, identity token, write permission, self-hosted runner, package publication, release, deployment, remote-ref mutation, or GitHub-settings mutation is available to repository code. Test mutation is confined to disposable runner content and the explicit temporary clones and runtime directories created by the maintained harnesses.

The first workflow uploads no browser trace, screenshot, profile, session file, build product, test result, or other artifact. GitHub's bounded job log is the only retained run output. Adding uploads requires a separate content, redaction, access, and retention policy.

## Local and hosted evidence separation

The staged-snapshot verifier remains the local exact-index pre-commit contract. Hosted CI validates the exact event checkout and does not claim that the GitHub index represents a developer's staged tree. Mutable advisory services such as `npm audit` remain separate local dependency evidence until a cross-language policy defines stable required-check semantics for changing advisory data.

Passing jobs establish only the tracked software checks for one event identity and declared environment. They do not establish task completion, document acceptance, operator approval, scientific validity, effect authority, release readiness, deployment readiness, publication, or production adoption.

## Default-branch enforcement

1. Land the reviewed workflow implementation without changing repository rules.
2. Observe all five stable checks on an implementation pull request and on the resulting `master` commit.
3. Under separate authorization, configure an exact `master` ruleset requiring pull requests, the five current checks from their observed GitHub Actions source, an up-to-date branch, conversation resolution, and protection from force pushes and deletion.
4. Do not require an approval count in the first ruleset because the repository currently has one operator and cannot satisfy an independent self-approval gate.
5. Treat approval requirements, bypass actors, merge queue adoption, automatic merge, and additional required checks as later explicit policy decisions.

Ruleset activation is a protected GitHub mutation and remains separate from workflow source review and merge. It does not authorize automatic merge or any release operation.

## Implementation sequence and non-goals

Implementation follows this architecture through a separate task and pull request: pin clean environments, implement the five stable jobs, prove their exact status identities and failure behavior, merge the workflow, observe `master`, and only then request ruleset activation.

- No workflow file or GitHub setting is added by the architecture-only slice.
- No generic workflow generator, reusable CI package, installer, daemon, worker, persistent database, or telemetry system is introduced.
- No model provider, protected owner effect, production service, release, deployment, package publication, or artifact publication is invoked.
- No passing status check is interpreted as human acceptance or permission for another operation.
