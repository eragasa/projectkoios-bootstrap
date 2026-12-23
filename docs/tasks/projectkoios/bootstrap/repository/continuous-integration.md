<!-- Generated from specs/json/tasks/projectkoios/bootstrap/repository/continuous-integration.json. -->

# Establish required continuous integration for Bootstrap

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/bootstrap/repository/continuous-integration.json`](../../../../../specs/json/tasks/projectkoios/bootstrap/repository/continuous-integration.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/bootstrap/repository/continuous-integration.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.bootstrap.repository.continuous-integration`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `35f6a37cc9a0d0db350144a7a44965963289408dcc781a6ffb5a60cf72015f8a`

## Purpose

Define, implement, verify, and separately activate repository-owned pull-request and default-branch checks for Project Koios Bootstrap. The work preserves the existing Python, TypeScript, document, browser, runtime-smoke, review, and protected-operation boundaries while replacing unenforced local-only validation with stable GitHub status evidence.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.bootstrap.repository.continuous-integration#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7249e8d31ab454c43944f15bb5aac89118fa8357ddf81f308e58eb84cf9be857` | 6034 |
| `repository-ownership-map` | maps/repositories.md | `4c0eb2c99b3b110a0b6ff9ff59b6614e20704202e8ec8d6c218ef8fa7a753f9d` | 10380 |
| `continuous-integration-policy` | docs/policy/dev/continuous-integration.md | `978b3ba1efe49bfed096770133c6885705201f2635c324829b173af0c635d7d4` | 10057 |
| `python-end-to-end-policy` | docs/policy/dev/python/end-to-end.md | `8f6b1b371b70b3247eecfbfc10e86d044c96eee9ba7e2f884fcf60f60a89b10f` | 3297 |
| `typescript-end-to-end-policy` | docs/policy/dev/typescript/end-to-end.md | `a8958abc5fe3f3f73cad830be5292bd965163e3044f4b373662addebd5f44b93` | 3154 |
| `python-test-layout-policy` | docs/policy/dev/python/source-mirrored-test-layout.md | `f39f96afa9ad5dcc07bae46c6f8b205135e4d292d7986afae93a05a559ef597c` | 6149 |
| `continuous-integration-architecture` | specs/json/architecture/projectkoios/bootstrap/repository/continuous-integration/index.json | `6fc75fa2db222ea614d743a4e6beea5961cf20df24d5f7aa29d580cff4ead058` | 11023 |
| `python-project-contract` | python/pyproject.toml | `33fa083eca300d1fec47e5c364dfdb2bcd12462ea858c96953776f630fe6d370` | 1880 |
| `typescript-project-contract` | typescript/package.json | `98bb32f1940433947ffaaba120ad5641e681bba4ff38775c1101680551404dda` | 1910 |
| `typescript-lockfile` | typescript/package-lock.json | `046dde2924af849222f33bcce9f97988b934f2560623c521f512dc55042e8dfe` | 142447 |

## Tasks

### `establish-bootstrap-continuous-integration` — Establish required continuous integration for Bootstrap

Deliver a reviewed architecture-to-workflow-to-ruleset chain that reports stable required checks for every Bootstrap pull request without granting release, deployment, publication, provider, or automatic-merge authority.

- Value: `integrity`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap mutation, review, push, merge, release, and deployment boundaries), `repository-ownership-map` (Bootstrap ownership of repository-specific application and harness composition), `continuous-integration-policy` (Stable checks, security, activation, and evidence requirements), `continuous-integration-architecture` (Parent-first Bootstrap CI ownership and check topology)

#### Inputs

- The reviewed Bootstrap repository, testing, document, containment, and protected-operation boundaries.
- The current Python and TypeScript project contracts and maintained verification commands.
- The current GitHub repository state with Actions enabled but no checked-in pull-request workflow, required checks, branch protection, or ruleset.

#### Outputs

- A reviewed Bootstrap CI architecture and policy.
- A pinned, least-privilege GitHub Actions workflow with five stable status checks.
- Pull-request and default-branch evidence for the exact check graph.
- A separately authorized `master` ruleset requiring the observed checks without creating an impossible approval gate.

#### Changes

- Define architecture and policy before workflow implementation.
- Pin clean Python, Node.js, dependency, browser, and action identities.
- Implement fixed document, Python, TypeScript, browser end-to-end, and runtime-smoke jobs.
- Validate exact event identity, failure behavior, no-provider execution, containment, cleanup, and stable check naming.
- Activate default-branch enforcement only after the workflow is merged and observed on `master`.

#### Acceptance

- Every pull request targeting `master` reports all five stable checks without path-filter omission or soft failure.
- The workflow has read-only GitHub permissions, persists no checkout credential, reads no secret, uploads no artifact, and invokes no provider, release, deployment, publication, or protected owner effect.
- Python and TypeScript environments install from reviewed pinned inputs; workflow and action revisions are immutable.
- The default-branch ruleset is applied only under separate authorization after the exact checks have passed on a pull request and `master`.
- Passing CI remains software evidence rather than task completion, human acceptance, automatic merge, or operational authority.

#### Non-goals

- Create a generic cross-repository CI framework, workflow generator, package manager, installer, daemon, worker, telemetry service, or persistent database.
- Add release, deployment, package publication, provider prompting, automatic merge, merge-queue adoption, or protected effect execution.
- Replace local staged-snapshot verification, language test policy, browser policy, owner review, or operator authorization.

### `define-continuous-integration-contract` — Define the Bootstrap continuous-integration contract

Review the parent architecture, policy, fixed check identities, security boundary, activation sequence, and nonclaims before adding a workflow or changing GitHub settings.

- Value: `clarity`
- Estimated size: `small`
- Requirements bindings: `bootstrap-agent-boundary` (Architecture-first execution and protected-operation boundaries), `continuous-integration-policy` (Normative repository CI policy), `continuous-integration-architecture` (Parent CI architecture)

#### Inputs

- Bootstrap ownership and protected-operation rules.
- The current language, browser, document, and runtime validation contracts.
- The observed absence of checked-in pull-request workflows and required status checks.

#### Outputs

- One parent architecture record, one repository CI policy, and one authoritative implementation task graph.

#### Changes

- Assign repository-specific CI composition to Bootstrap.
- Define the exact repository-specific `bootstrap-ci-documents`, `bootstrap-ci-python`, `bootstrap-ci-typescript`, `bootstrap-ci-browser-e2e`, and `bootstrap-ci-runtime-smoke` required job contexts under workflow `Bootstrap CI`.
- Separate workflow source, workflow merge, observed evidence, and ruleset activation.
- Record least-privilege, no-secret, no-artifact-upload, no-provider, and no-publication boundaries.

#### Acceptance

- Architecture and policy are reviewed before `.github/workflows` exists.
- The contract has one owner for every check and does not duplicate language or end-to-end semantics.
- No workflow, ruleset, branch protection, release, deployment, or provider operation is authorized by the architecture record.

#### Non-goals

- Implement the workflow or mutate GitHub settings in the architecture-only slice.
- Define CI policy for another repository.

### `pin-continuous-integration-environments` — Pin continuous-integration environments

Create reproducible clean-install inputs for the future workflow without introducing an installer or silently resolving mutable toolchains on every run.

- Value: `reproducibility`
- Estimated size: `medium`
- Requirements bindings: `continuous-integration-policy` (Clean-install, immutable-action, and no-cache requirements), `python-project-contract` (Python runtime and development dependency inputs), `typescript-project-contract` (TypeScript scripts and declared dependencies), `typescript-lockfile` (Exact TypeScript dependency graph)

#### Inputs

- The reviewed CI architecture and policy.
- The Python project and development dependencies.
- The TypeScript workspace lockfile and compatible Chrome requirement.

#### Outputs

- Reviewed Python, Node.js, dependency, browser, and immutable action identities for CI.

#### Changes

- Pin one reviewed Python 3.14 runtime and one reviewed Node.js runtime.
- Add one tracked exact Python CI constraints or lock artifact and install the Python project against it without update.
- Retain `npm ci` and the tracked TypeScript lockfile as the TypeScript installation boundary.
- Pin every GitHub Action to a full commit SHA with its reviewed upstream release recorded.
- Use clean GitHub-hosted runners without a dependency or build cache in the first slice.

#### Acceptance

- A clean runner installs the declared environments without modifying tracked dependency artifacts.
- No floating action reference, ambient interpreter, ambient Node.js runtime, mutable npm install, private registry, or secret is required.
- The pinned Chrome channel is compatible with the tracked Playwright harness.

#### Non-goals

- Create a package manager, installer, dependency-update bot, private mirror, or cache service.
- Publish a Python or TypeScript package.

### `implement-documents-check` — Implement the documents CI check

Report deterministic document, configuration-schema, architecture-topology, shell-syntax, whitespace, and checkout-cleanliness evidence for the exact event commit.

- Value: `integrity`
- Estimated size: `small`
- Requirements bindings: `continuous-integration-policy` (Documents job contract), `continuous-integration-architecture` (Stable documents check identity and evidence boundary)

#### Inputs

- Pinned CI environments.
- The maintained document renderer, topology verifier, schema generator, and tracked shell sources.

#### Outputs

- The stable `bootstrap-ci-documents` required job context under workflow `Bootstrap CI`.

#### Changes

- Run control-console configuration-schema verification.
- Run Tasks and Architecture rendering in check mode.
- Run Bootstrap architecture-topology verification.
- Validate every tracked `#!/bin/sh` file with `/bin/sh -n`.
- Run exact-range Git whitespace validation where applicable and require a clean checkout after verification.

#### Acceptance

- Stale generated Markdown, stale schemas, invalid topology, broken repository-relative links, shell syntax failures, whitespace errors, and verification rewrites fail the job.
- The job validates the event checkout and does not claim to validate a developer's staged index.

#### Non-goals

- Replace local staged-snapshot verification.
- Write generated files in CI.

### `implement-python-check` — Implement the Python CI check

Run the complete maintained Python verification and exact-diff structural test-layout check in one stable required job.

- Value: `verification`
- Estimated size: `small`
- Requirements bindings: `python-project-contract` (Maintained Python test, lint, format, and type configuration), `python-test-layout-policy` (Exact-base/head source-mirrored layout requirements), `continuous-integration-policy` (Stable Python check and event-identity contract)

#### Inputs

- Pinned Python CI environment.
- The exact event base and head identities.
- The Python project and source-mirrored test-layout policy.

#### Outputs

- The stable `bootstrap-ci-python` required job context under workflow `Bootstrap CI`.

#### Changes

- Run the complete Pytest suite.
- Run Ruff check and Ruff format check over `python/src` and `python/tests`.
- Run MyPy over `python/src` and `python/tests`.
- Run the source-mirrored layout verifier against exact base and head commits.

#### Acceptance

- Tests, lint, formatting, types, or applicable layout violations fail the job.
- The layout check imports no owner code and does not force migration of modified legacy tests.
- A no-applicable-path result is not presented as behavioral test coverage.

#### Non-goals

- Change Python test semantics, migrate legacy layout, or infer scientific validity.
- Run a provider or protected owner effect.

### `implement-typescript-check` — Implement the TypeScript CI check

Run clean-lockfile TypeScript library and application validation in one stable required job.

- Value: `verification`
- Estimated size: `small`
- Requirements bindings: `typescript-project-contract` (Maintained TypeScript checks and build scripts), `typescript-lockfile` (Exact clean-install dependency graph), `continuous-integration-policy` (Stable TypeScript check contract)

#### Inputs

- Pinned Node.js CI environment.
- The TypeScript project scripts and exact lockfile.

#### Outputs

- The stable `bootstrap-ci-typescript` required job context under workflow `Bootstrap CI`.

#### Changes

- Install through `npm ci` without updating the lockfile.
- Run reusable-library and application tests.
- Run ESLint and all TypeScript type checks.
- Build the reusable library, server peer, and production browser bundles.

#### Acceptance

- Lockfile mismatch, tests, lint, type checking, or production build failures fail the job.
- The job publishes no package or build artifact.
- Mutable advisory-service results are not silently mixed into the initial required status.

#### Non-goals

- Publish `@projectkoios/core` or the control-console application.
- Create a required dependency-audit policy without Python parity and mutable-advisory semantics.

### `implement-browser-end-to-end-check` — Implement the browser end-to-end CI check

Run the production real-Chrome console audit with deterministic provider replacements, disposable mutation fixtures, and complete process cleanup.

- Value: `verification`
- Estimated size: `medium`
- Requirements bindings: `python-end-to-end-policy` (Python application, process, containment, and cleanup requirements), `typescript-end-to-end-policy` (Real-Chrome browser, production bundle, and artifact requirements), `continuous-integration-policy` (Stable browser job and no-upload boundary)

#### Inputs

- Passing pinned Python and TypeScript setup contracts.
- A compatible installed Chrome channel.
- The tracked Python and TypeScript browser end-to-end policies.

#### Outputs

- The stable `bootstrap-ci-browser-e2e` required job context under workflow `Bootstrap CI`.

#### Changes

- Install clean Python and TypeScript environments and the reviewed compatible Chrome channel.
- Run `npm run test:e2e` with one worker through the tracked FastAPI audit command and framed TypeScript peer.
- Keep provider and adaptive responses deterministic and offline.
- Retain no uploaded profile, trace, screenshot, video, result file, or repository mutation.

#### Acceptance

- Page, browser-console, server, protocol, containment, mutation-fixture, responsive, assertion, or cleanup failures fail the job.
- The selected checkout remains unchanged and every fixture or managed process is removed.
- No real provider prompt, credential, browser profile, or persistent session database is used.

#### Non-goals

- Establish visual acceptance, complete accessibility, production provider behavior, release readiness, or deployment readiness.
- Upload browser artifacts in the first workflow.

### `implement-runtime-smoke-check` — Implement the installed-runtime smoke CI check

Prove the production console lifecycle and Pi-native session continuity on an exact-HEAD disposable clone without prompting a provider.

- Value: `verification`
- Estimated size: `medium`
- Requirements bindings: `continuous-integration-policy` (Installed runtime-smoke check contract), `python-project-contract` (Production Python console runtime dependency contract), `typescript-project-contract` (Production TypeScript peer and browser build contract)

#### Inputs

- Passing pinned Python and TypeScript setup contracts.
- The tracked provider-free runtime-smoke command.

#### Outputs

- The stable `bootstrap-ci-runtime-smoke` required job context under workflow `Bootstrap CI`.

#### Changes

- Run `scripts/verify-control-console-runtime-smoke` after clean dependency installation.
- Require exact source and fixture HEAD equality.
- Exercise production start, stop, restart, project health, Pi-native session list, and resume.
- Require `providerPrompted: false`, removed runtime state, and no surviving process.

#### Acceptance

- Clone mismatch, build failure, listener conflict, session discontinuity, process identity mismatch, cleanup failure, or provider prompting fails the job.
- The source checkout remains unchanged and runtime state stays disposable.

#### Non-goals

- Submit a provider prompt, validate model quality, deploy a service, or create autostart.
- Claim global process supervision or exactly-once session behavior.

### `validate-continuous-integration-graph` — Validate the continuous-integration check graph

Prove the exact workflow revision, stable check identities, least privilege, clean installs, expected failures, and pull-request/default-branch evidence before enforcement.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `continuous-integration-policy` (Stable-status, failure, security, and evidence requirements), `continuous-integration-architecture` (Workflow-to-ruleset implementation sequence)

#### Inputs

- The implemented five-job workflow.
- A pull request containing the workflow implementation.
- The resulting `master` workflow run after separately authorized merge.

#### Outputs

- Reviewable pull-request and default-branch evidence for all five stable checks and their security boundary.

#### Changes

- Inspect the effective workflow permissions, immutable action pins, checkout identity, timeouts, and absence of secrets and uploads.
- Confirm all five repository-specific status identities appear on the pull request and `master` and are emitted by the observed GitHub Actions application.
- Exercise or inspect fail-closed behavior for a representative document, Python, TypeScript, browser, and runtime-smoke failure without weakening the final workflow.
- Verify clean working-tree and process cleanup after successful runs.

#### Acceptance

- Every stable status appears and passes at the exact reviewed workflow revision on a pull request and `master`.
- No job is conditionally absent, soft-failed, privileged, secret-bearing, artifact-uploading, provider-prompting, or mutation-authorized.
- Validation distinguishes hosted software evidence from human acceptance and later GitHub-settings authorization.

#### Non-goals

- Activate the ruleset before the exact checks exist on `master`.
- Treat an infrastructure outage as a passing check.

### `activate-master-ruleset` — Activate the master branch ruleset

Under separate explicit authorization, require the exact observed CI statuses on `master` without authorizing automatic merge or an impossible self-approval requirement.

- Value: `safety`
- Estimated size: `small`
- Requirements bindings: `bootstrap-agent-boundary` (Separate authorization for repository settings, merge, and protected operations), `continuous-integration-policy` (Default-branch enforcement contract), `continuous-integration-architecture` (Observed-check prerequisite and ruleset nonclaims)

#### Inputs

- Passing pull-request and `master` evidence for the exact five stable checks.
- Separate authorization for the GitHub repository-settings mutation.

#### Outputs

- An enforced `master` ruleset requiring pull requests, current branches, conversation resolution, the five GitHub Actions checks, and protection from force pushes and deletion.

#### Changes

- Create or update the `master` ruleset with the exact observed repository-specific status identities and select the observed GitHub Actions application as each check's expected source rather than accepting any source.
- Require the branch to be up to date and changes to arrive through a pull request.
- Require conversation resolution and block force pushes and branch deletion.
- Retain zero required approvals initially and leave merge queue, bypass actors, and automatic merge disabled unless separately decided.

#### Acceptance

- GitHub reports the ruleset active for `master` with the exact intended requirements and the observed GitHub Actions application as each required check's expected source.
- A pull request cannot merge while a required check is missing, pending, or failing.
- The sole operator is not blocked by an impossible independent-approval requirement.
- The ruleset grants no release, deployment, publication, provider, effect, or automatic-merge authority.

#### Non-goals

- Force push, rewrite history, create bypass users, enable automatic merge, or adopt a merge queue.
- Apply policy to another repository.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `establish-bootstrap-continuous-integration` | `define-continuous-integration-contract` | Defines ownership, stable checks, security, activation order, and nonclaims before implementation. |
| `establish-bootstrap-continuous-integration` | `pin-continuous-integration-environments` | Provides reproducible clean-install identities for every hosted check. |
| `establish-bootstrap-continuous-integration` | `implement-documents-check` | Provides deterministic document, schema, topology, shell, whitespace, and cleanliness evidence. |
| `establish-bootstrap-continuous-integration` | `implement-python-check` | Provides complete Python and structural test-layout evidence. |
| `establish-bootstrap-continuous-integration` | `implement-typescript-check` | Provides clean-lockfile TypeScript test, lint, type, and build evidence. |
| `establish-bootstrap-continuous-integration` | `implement-browser-end-to-end-check` | Provides deterministic production-browser, containment, mutation-fixture, responsive, and cleanup evidence. |
| `establish-bootstrap-continuous-integration` | `implement-runtime-smoke-check` | Provides exact-HEAD production lifecycle and Pi-native session continuity evidence without a provider prompt. |
| `establish-bootstrap-continuous-integration` | `validate-continuous-integration-graph` | Confirms the exact five checks, least privilege, failure behavior, and observed pull-request and default-branch statuses. |
| `establish-bootstrap-continuous-integration` | `activate-master-ruleset` | Separately enforces the already observed checks on `master` without automatic merge or an impossible approval gate. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `define-continuous-integration-contract` | One parent architecture record, one repository CI policy, and one authoritative implementation task graph. | `pin-continuous-integration-environments` | The reviewed CI architecture and policy. | Toolchain and dependency pins must implement the reviewed security and reproducibility boundary. |
| `pin-continuous-integration-environments` | Reviewed Python, Node.js, dependency, browser, and immutable action identities for CI. | `implement-documents-check` | Pinned CI environments. | Document verification must run in the same reproducible Python environment required by the workflow. |
| `pin-continuous-integration-environments` | Reviewed Python, Node.js, dependency, browser, and immutable action identities for CI. | `implement-python-check` | Pinned Python CI environment. | Python evidence is meaningful only after the exact runtime and dependency inputs are fixed. |
| `pin-continuous-integration-environments` | Reviewed Python, Node.js, dependency, browser, and immutable action identities for CI. | `implement-typescript-check` | Pinned Node.js CI environment. | TypeScript evidence is meaningful only after the runtime and lockfile installation boundary are fixed. |
| `implement-python-check` | The stable `bootstrap-ci-python` required job context under workflow `Bootstrap CI`. | `implement-browser-end-to-end-check` | Passing pinned Python and TypeScript setup contracts. | The browser audit crosses the Python application boundary and reuses its reviewed clean-install contract. |
| `implement-typescript-check` | The stable `bootstrap-ci-typescript` required job context under workflow `Bootstrap CI`. | `implement-browser-end-to-end-check` | Passing pinned Python and TypeScript setup contracts. | The browser audit builds and exercises the reviewed TypeScript library, peer, and application bundles. |
| `implement-python-check` | The stable `bootstrap-ci-python` required job context under workflow `Bootstrap CI`. | `implement-runtime-smoke-check` | Passing pinned Python and TypeScript setup contracts. | The installed lifecycle smoke uses the production Python controller and its pinned environment. |
| `implement-typescript-check` | The stable `bootstrap-ci-typescript` required job context under workflow `Bootstrap CI`. | `implement-runtime-smoke-check` | Passing pinned Python and TypeScript setup contracts. | The installed lifecycle smoke builds and launches the production TypeScript peer and browser assets. |
| `implement-documents-check` | The stable `bootstrap-ci-documents` required job context under workflow `Bootstrap CI`. | `validate-continuous-integration-graph` | The implemented five-job workflow. | Graph validation requires the exact documents status identity and its failure behavior. |
| `implement-python-check` | The stable `bootstrap-ci-python` required job context under workflow `Bootstrap CI`. | `validate-continuous-integration-graph` | The implemented five-job workflow. | Graph validation requires the exact Python status identity and its failure behavior. |
| `implement-typescript-check` | The stable `bootstrap-ci-typescript` required job context under workflow `Bootstrap CI`. | `validate-continuous-integration-graph` | The implemented five-job workflow. | Graph validation requires the exact TypeScript status identity and its failure behavior. |
| `implement-browser-end-to-end-check` | The stable `bootstrap-ci-browser-e2e` required job context under workflow `Bootstrap CI`. | `validate-continuous-integration-graph` | The implemented five-job workflow. | Graph validation requires the exact browser status identity and no-provider cleanup evidence. |
| `implement-runtime-smoke-check` | The stable `bootstrap-ci-runtime-smoke` required job context under workflow `Bootstrap CI`. | `validate-continuous-integration-graph` | The implemented five-job workflow. | Graph validation requires the exact installed-runtime status identity and process-cleanup evidence. |
| `validate-continuous-integration-graph` | Reviewable pull-request and default-branch evidence for all five stable checks and their security boundary. | `activate-master-ruleset` | Passing pull-request and `master` evidence for the exact five stable checks. | GitHub enforcement must reference checks already observed at their exact stable identities. |
