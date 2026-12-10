<!-- Generated from specs/json/tasks/workflow-references-consumption-routing.json. -->

# Route Workflow consumption into References without duplicating owner work

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/workflow-references-consumption-routing.json`](../../specs/json/tasks/workflow-references-consumption-routing.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/workflow-references-consumption-routing.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.workflow-references-consumption-routing`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `16ceaa6a43a9a7d8c2e0736d0cb4c7bcef372cd0ba86c39ad3aaf415408aa255`

## Purpose

Record the exact merged Workflow and References baselines, preserve the completed References consumer-acceptance slice, define the next bounded References repin and acceptance task, and keep the later effectful owner-fixture implementation behind a separate owner-authority gate.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.workflow-references-consumption-routing#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7696c43c1d448f3faf4044ab750eb4dd5d0bc7a2ec43e839fdf17e480d5fb966` | 5294 |
| `repository-ownership-map` | maps/repositories.md | `144584582162c335528e0d12bf8f705d667616ffed078abbbf545546fa905de2` | 6888 |
| `workflow-effect-boundary` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json | `122d93b5f289043ebc0ca2fef67eb017548b53e3ccc98f35321262e24baeb31d` | 6229 |
| `task-context-preflight` | docs/tasks/coordination/task-context-preflight/index.md | `8220cbeffea5e660d1d6c5d1e8dca0a53fe7c94ca8a6393772ebc94ebf8a4b51` | 4280 |

## Tasks

### `coordinate-workflow-references-consumption` — Coordinate Workflow consumption by References

Provide one reviewed cross-repository routing record that distinguishes merged reusable baselines, completed acceptance evidence, the next bounded owner task, and protected future implementation work.

- Value: `coordination`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap routing and cross-repository mutation boundaries), `repository-ownership-map` (Workflow and consolidated References ownership), `workflow-effect-boundary` (Bootstrap versus Workflow effect ownership boundary), `task-context-preflight` (Fresh owner-worktree evidence before task creation or routing)

#### Inputs

- Workflow master d4d9739a4c38f3516cbf616c8c671638e99e78cd, which contains repin 45cdcee38800468b49f89fd1db76d2df6df57f0b and Project Koios revision e04fd9a715f3cd8546186fec7fb07bbda41238b1.
- References main b2892fb5347696ff24586456c19f4b17315fac49, which contains merged PR #39 consumer acceptance against the prior Workflow b9d016935ab9807861c03e797dc7d53aa057cff4 baseline.
- Bootstrap ownership, task-context, and Workflow external-effect boundaries.

#### Outputs

- An exact nonduplicative route from the merged Workflow baseline to a bounded References-owned repin and acceptance task, with the effectful owner-fixture slice retained as a separate gate.

#### Changes

- Record Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd and References b2892fb5347696ff24586456c19f4b17315fac49 as the current merged routing baselines.
- Treat References PR #39 and experimental/references_workflow as completed optional consumer-acceptance evidence rather than work to recreate.
- Define the exact next References-owned repin and acceptance scope without mutating References from Bootstrap.
- Keep retained intent and outcome evidence, ambiguous-outcome reconciliation, redispatch policy, provider execution, credentials, migration, deployment, and publication outside that repin task.
- Require a fresh owner-repository task context and separate cross-repository mutation authorization before References implementation begins.

#### Acceptance

- The routing record names immutable merged revisions for Workflow and References and the exact Project Koios revision consumed by Workflow.
- No lane duplicates References PR #39 or treats an unmerged branch as reusable provenance.
- The next References repin and acceptance task is bounded independently from the later effectful owner-fixture slice.
- Bootstrap changes no Workflow or References files, branches, tasks, pull requests, releases, or publication state.

#### Non-goals

- Implement Workflow runtime, effect, replay, reconciliation, or completion semantics in Bootstrap.
- Create a second Workflow or References semantic authority.
- Authorize References mutation, pull-request merge, release, deployment, or publication through this Bootstrap record.
- Treat successful synthetic acceptance as production effect-host readiness.

### `record-merged-consumption-baselines` — Record merged Workflow and References consumption baselines

Distinguish merged reusable provenance from predecessor acceptance and unmerged branch evidence before downstream routing.

- Value: `traceability`
- Estimated size: `small`
- Requirements bindings: `repository-ownership-map` (Workflow and References owner routing), `task-context-preflight` (Linked-worktree and task-authority selection requirements)

#### Inputs

- Workflow master d4d9739a4c38f3516cbf616c8c671638e99e78cd.
- References main b2892fb5347696ff24586456c19f4b17315fac49.
- References PR #39 consumer-acceptance evidence against Workflow b9d016935ab9807861c03e797dc7d53aa057cff4.

#### Outputs

- One exact baseline and predecessor-evidence statement for downstream routing.

#### Changes

- Record Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd as the merged reusable baseline containing the latest Project Koios repin.
- Record References b2892fb5347696ff24586456c19f4b17315fac49 as the current merged owner baseline.
- Retain PR #39 as completed optional acceptance evidence and prohibit a duplicate pilot or reconciliation lane.

#### Acceptance

- Every routed revision is a full immutable commit present on the named merged default branch.
- The prior b9d016935ab9807861c03e797dc7d53aa057cff4 acceptance remains evidence rather than the latest adoption target.
- Dirty legacy worktrees and predecessor feature branches are not selected as current task authority.

#### Non-goals

- Repin References or change any owner repository.
- Claim release, deployment, or production adoption.

### `route-references-repin-acceptance` — Route the bounded References repin and acceptance task

Define an owner-executable References task that updates exact Workflow and Project Koios provenance and reruns the already maintained acceptance chain without adding an effect host.

- Value: `compatibility`
- Estimated size: `medium`
- Requirements bindings: `repository-ownership-map` (References ownership of ingestion, search, rendering, and reference implementation), `workflow-effect-boundary` (Effect-host and runtime state excluded from Bootstrap routing), `task-context-preflight` (Required owner worktree, task, branch, HEAD, and session evidence)

#### Inputs

- References main b2892fb5347696ff24586456c19f4b17315fac49.
- Workflow master d4d9739a4c38f3516cbf616c8c671638e99e78cd.
- Project Koios revision e04fd9a715f3cd8546186fec7fb07bbda41238b1.
- The merged References #39 optional workflow-consumer-acceptance slice.

#### Outputs

- A separately authorized References-owned task and validated owner revision repinned to the merged Workflow and Project Koios baselines.

#### Changes

- Create a fresh References branch from b2892fb5347696ff24586456c19f4b17315fac49 only after owner authorization and task-context verification.
- Update exact Workflow runtime and SDK provenance from b9d016935ab9807861c03e797dc7d53aa057cff4 to d4d9739a4c38f3516cbf616c8c671638e99e78cd.
- Reconcile the exact Project Koios provenance to e04fd9a715f3cd8546186fec7fb07bbda41238b1 and update locks, assertions, and documentation only where required.
- Rerun the existing pure, mixed, effectful, replay, seven-wheel workspace, build, and isolated-install acceptance appropriate to the repin.
- Preserve optional test-only consumption; do not make Workflow a mandatory References runtime dependency.

#### Acceptance

- References validates the existing acceptance slice against Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd and Project Koios e04fd9a715f3cd8546186fec7fb07bbda41238b1.
- The repin introduces no provider execution, credentials, effect-host storage, migration, deployment, or publication.
- The owner records exact provenance and leaves the later effectful fixture outside this task.
- References implementation begins only after separate cross-repository mutation authorization.

#### Non-goals

- Implement retained owner intent or outcome storage.
- Choose ambiguous-outcome reconciliation or redispatch policy.
- Execute OpenAlex or another provider operation.
- Merge, release, deploy, or publish without separate owner authorization.

### `gate-effectful-owner-fixture` — Keep the References effectful owner fixture behind a separate gate

Prevent provenance repinning from implicitly authorizing retained effect evidence, owner execution, or ambiguous-outcome policy.

- Value: `risk-reduction`
- Estimated size: `small`
- Requirements bindings: `bootstrap-agent-boundary` (Protected operation and owner mutation boundaries), `workflow-effect-boundary` (Retained effects, replay, uncertainty, and cancellation ownership)

#### Inputs

- A merged and validated References repin to Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd.
- A separately reviewed References owner operation and storage boundary.

#### Outputs

- A future References-owned task, or an explicit decision not to create one, for the bounded effectful owner-fixture slice.

#### Changes

- Require References to select one owner operation and define retained intent and outcome evidence before implementation.
- Require explicit capability admission, correlation, uncertain-outcome reconciliation, and fail-closed redispatch rules.
- Keep provider execution, credentials, migration, deployment, and publication under their separate protected-operation boundaries.

#### Acceptance

- No owner fixture is implemented as part of the repin and acceptance task.
- Any later fixture has an exact References-owned task, source evidence, authority boundary, and independent validation plan.
- Bootstrap remains routing authority only and owns no Workflow effect or References provider state.

#### Non-goals

- Predetermine the selected owner operation or provider.
- Create a generic effect host, workflow engine, queue, or persistent orchestration service in Bootstrap.
- Infer production readiness from synthetic acceptance.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `coordinate-workflow-references-consumption` | `record-merged-consumption-baselines` | Establishes the exact merged provenance and completed predecessor evidence used by all routing decisions. |
| `coordinate-workflow-references-consumption` | `route-references-repin-acceptance` | Defines the next bounded owner task without duplicating the merged References acceptance slice. |
| `coordinate-workflow-references-consumption` | `gate-effectful-owner-fixture` | Separates future effect-host evidence and policy from provenance repinning. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `record-merged-consumption-baselines` | One exact baseline and predecessor-evidence statement for downstream routing. | `route-references-repin-acceptance` | References main b2892fb5347696ff24586456c19f4b17315fac49. | The owner repin must start from exact merged revisions and must not recreate predecessor acceptance work. |
| `route-references-repin-acceptance` | A separately authorized References-owned task and validated owner revision repinned to the merged Workflow and Project Koios baselines. | `gate-effectful-owner-fixture` | A merged and validated References repin to Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd. | Effect-host fixture work must target the accepted owner dependency chain rather than combine policy and provenance changes. |
