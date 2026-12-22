<!-- Generated from specs/json/tasks/workflow-references-consumption-routing.json. -->

# Route Workflow consumption into References without duplicating owner work

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/workflow-references-consumption-routing.json`](../../specs/json/tasks/workflow-references-consumption-routing.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/workflow-references-consumption-routing.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.workflow-references-consumption-routing`
- Document version: `0.5.0`
- Status: **Draft**
- Source SHA-256: `7be4301e0ecff0f98d9bf54b7ad256ae7985249bdbf56da3758c6f54c31d976f`

## Purpose

Record the exact merged Workflow and References baselines, preserve the completed References consumer-acceptance and repin slices, and preserve the separately authorized References-owned reference-document provision effectful fixture merged by PR #41 without transferring Workflow, provider, document, or publication authority to Bootstrap.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.workflow-references-consumption-routing#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7249e8d31ab454c43944f15bb5aac89118fa8357ddf81f308e58eb84cf9be857` | 6034 |
| `repository-ownership-map` | maps/repositories.md | `4c0eb2c99b3b110a0b6ff9ff59b6614e20704202e8ec8d6c218ef8fa7a753f9d` | 10380 |
| `workflow-effect-boundary` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json | `e4e6a3bf75a4a0ae6b1b22dea380ff16e0bf308e7e176a8956764f2f33f768f4` | 6947 |
| `task-context-preflight` | docs/tasks/coordination/task-context-preflight/index.md | `8220cbeffea5e660d1d6c5d1e8dca0a53fe7c94ca8a6393772ebc94ebf8a4b51` | 4280 |

## Tasks

### `coordinate-workflow-references-consumption` — Coordinate Workflow consumption by References

Provide one reviewed cross-repository routing record that distinguishes merged reusable baselines, completed acceptance and repin evidence, the exact owner task, its merged implementation evidence, and protected future production work.

- Value: `coordination`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap routing and cross-repository mutation boundaries), `repository-ownership-map` (Workflow and consolidated References ownership), `workflow-effect-boundary` (Bootstrap versus Workflow effect ownership boundary), `task-context-preflight` (Fresh owner-worktree evidence before task creation or routing)

#### Inputs

- Workflow master d4d9739a4c38f3516cbf616c8c671638e99e78cd, which contains repin 45cdcee38800468b49f89fd1db76d2df6df57f0b and Project Koios revision e04fd9a715f3cd8546186fec7fb07bbda41238b1.
- References main 7f259105406ad318b481ca92e0037b6609977886, which contains merged PR #40 repin and acceptance evidence; predecessor main b2892fb5347696ff24586456c19f4b17315fac49 contains merged PR #39 consumer acceptance.
- References PR #41 merged as ecfffa59d67b0c3d390bac4faba106ef43390373 with tree 8c71adce85d772797330fd81bfd466c90dc9ceae and exact head parent 934090a13d0b3d16287c4e9798b2b92e548795b4.
- Bootstrap ownership, task-context, and Workflow external-effect boundaries.

#### Outputs

- An exact nonduplicative route from the merged Workflow and References baselines through authoritative task projectkoios.tasks.references.workflows.documents.pdf.provision#implement-effectful-owner-fixture to merged References revision ecfffa59d67b0c3d390bac4faba106ef43390373.

#### Changes

- Supersede the rejected hyphen-concatenated route identity projectkoios.tasks.workflow-reference-document-provision-owner-fixture#implement-reference-document-provision-effectful-owner-fixture with the semantic identity projectkoios.tasks.references.workflows.documents.pdf.provision#implement-effectful-owner-fixture without retaining an active alias; preserve the old identity only as immutable routing history.
- Record Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd and References 7f259105406ad318b481ca92e0037b6609977886 as the fixture's merged routing baselines.
- Treat References PR #39 consumer acceptance and PR #40 exact repin and acceptance as completed predecessor evidence rather than work to recreate.
- Record References PR #41 merge ecfffa59d67b0c3d390bac4faba106ef43390373 and tree 8c71adce85d772797330fd81bfd466c90dc9ceae as the completed bounded owner-fixture evidence.
- Select the existing document-named ProvideReferencePdf.provide owner action as the first bounded References effectful fixture.
- Define the exact References task identity, isolated fixture paths, retained evidence contract, backend-specific reconciliation boundary, staged-document requirement, and validation without mutating References from Bootstrap.
- Do not invent AssetType, preserve an asset-named alias, or broaden the fixture into an asset-domain rename.
- Keep provider execution, credentials, production migration, repair, deployment, release, and publication outside the fixture task.
- Require fresh References task-context evidence and separate cross-repository mutation authorization before implementation begins.

#### Acceptance

- The routing record names immutable merged revisions for Workflow and References and the exact Project Koios revision consumed by both.
- No lane duplicates References PR #39 or PR #40, or selects a dirty legacy worktree as current authority.
- The merged owner fixture uses document terminology, one existing composed owner action, and one bounded effect contract without creating a generic host.
- The route requires a durable staged-document reference and exact backend-specific read-only observation rather than placing bytes, paths, or live capabilities in Workflow payloads.
- Bootstrap changes no Workflow or References files, branches, tasks, pull requests, releases, or publication state.

#### Non-goals

- Implement Workflow runtime, effect, replay, reconciliation, or completion semantics in Bootstrap.
- Create a second Workflow or References semantic authority.
- Authorize References mutation, pull-request merge, release, deployment, or publication through this Bootstrap record.
- Treat successful synthetic acceptance as production effect-host readiness.

### `record-merged-consumption-baselines` — Record the merged Workflow and References adoption chain

Distinguish the current merged Workflow and References provenance from predecessor acceptance evidence before routing an effectful owner fixture.

- Value: `traceability`
- Estimated size: `small`
- Requirements bindings: `repository-ownership-map` (Workflow and References owner routing), `task-context-preflight` (Linked-worktree and task-authority selection requirements)

#### Inputs

- Workflow master d4d9739a4c38f3516cbf616c8c671638e99e78cd.
- References main 7f259105406ad318b481ca92e0037b6609977886.
- References PR #39 consumer-acceptance evidence at predecessor main b2892fb5347696ff24586456c19f4b17315fac49 and PR #40 exact repin and acceptance evidence.

#### Outputs

- One exact merged Workflow-to-References adoption chain and predecessor-evidence statement for downstream routing.

#### Changes

- Record Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd as the merged reusable baseline containing the Project Koios e04fd9a715f3cd8546186fec7fb07bbda41238b1 repin.
- Record References 7f259105406ad318b481ca92e0037b6609977886 as the current merged owner baseline containing PR #40.
- Retain PR #39 as predecessor optional consumer acceptance and PR #40 as completed exact repin and acceptance evidence.

#### Acceptance

- Every routed revision is a full immutable commit present on the named merged default branch.
- The prior b9d016935ab9807861c03e797dc7d53aa057cff4 and b2892fb5347696ff24586456c19f4b17315fac49 chain remains predecessor evidence rather than the current adoption target.
- Dirty legacy worktrees and predecessor feature branches are not selected as current task authority.

#### Non-goals

- Repin References or change any owner repository.
- Claim release, deployment, or production adoption.

### `route-references-repin-acceptance` — Record the completed References repin and acceptance

Preserve the exact merged References result that updates Workflow and Project Koios provenance and passes the maintained acceptance chain without adding an effect host.

- Value: `compatibility`
- Estimated size: `medium`
- Requirements bindings: `repository-ownership-map` (References ownership of ingestion, search, rendering, and reference implementation), `workflow-effect-boundary` (Effect-host and runtime state excluded from Bootstrap routing), `task-context-preflight` (Required owner worktree, task, branch, HEAD, and session evidence)

#### Inputs

- References predecessor main b2892fb5347696ff24586456c19f4b17315fac49.
- Workflow master d4d9739a4c38f3516cbf616c8c671638e99e78cd.
- Project Koios revision e04fd9a715f3cd8546186fec7fb07bbda41238b1.
- The merged References #39 optional workflow-consumer-acceptance slice.

#### Outputs

- Merged References revision 7f259105406ad318b481ca92e0037b6609977886 with validated Workflow and Project Koios provenance.

#### Changes

- Preserve the exact PR #40 result that repins Workflow runtime and SDK provenance from b9d016935ab9807861c03e797dc7d53aa057cff4 to d4d9739a4c38f3516cbf616c8c671638e99e78cd.
- Preserve exact Project Koios provenance e04fd9a715f3cd8546186fec7fb07bbda41238b1 and the required lock, assertion, generated-document, and documentation updates.
- Preserve the completed pure, mixed, effectful, replay, seven-wheel workspace, build, and isolated-install acceptance evidence.
- Keep Workflow consumption optional and test-only for normal References use.

#### Acceptance

- References main is exactly 7f259105406ad318b481ca92e0037b6609977886 and contains merged PR #40.
- The merged repin validates against Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd and Project Koios e04fd9a715f3cd8546186fec7fb07bbda41238b1.
- The repin introduced no provider execution, credentials, effect-host storage, migration, deployment, release, or publication.
- The later effectful fixture remained outside PR #40.

#### Non-goals

- Implement retained owner intent or outcome storage.
- Choose ambiguous-outcome reconciliation or redispatch policy.
- Execute OpenAlex or another provider operation.
- Merge, release, deploy, or publish without separate owner authorization.

### `gate-effectful-owner-fixture` — Route the reference-document provision effectful owner fixture

Define a bounded References-owned proof that binds Workflow effectful intent, outcome, reconciliation, and replay semantics to the existing ProvideReferencePdf.provide owner action without creating a production host or weakening document/reference authority.

- Value: `risk-reduction`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Protected operation and owner mutation boundaries), `workflow-effect-boundary` (Retained effects, replay, uncertainty, and cancellation ownership)

#### Inputs

- References main 7f259105406ad318b481ca92e0037b6609977886 with Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd and Project Koios e04fd9a715f3cd8546186fec7fb07bbda41238b1.
- Existing References owner action ProvideReferencePdf.provide with composed ReceivePdf receipt and BindPdfToReference binding effects.
- A separately authorized References task projectkoios.tasks.references.workflows.documents.pdf.provision#implement-effectful-owner-fixture and fresh owner worktree.
- The superseded external route identity projectkoios.tasks.workflow-reference-document-provision-owner-fixture#implement-reference-document-provision-effectful-owner-fixture as immutable authorization provenance, not an active alias.
- Merged References PR #41 at ecfffa59d67b0c3d390bac4faba106ef43390373 with tree 8c71adce85d772797330fd81bfd466c90dc9ceae.

#### Outputs

- Merged References revision ecfffa59d67b0c3d390bac4faba106ef43390373 containing the validated isolated owner fixture with retained canonical effect intent, outcome, attempt evidence, a closed transition matrix, and query-only reconciliation for reference-document PDF provision.

#### Changes

- Preserve PR #41 as completed owner evidence rather than reopening or duplicating the fixture implementation.
- Create authoritative References task source specs/json/tasks/projectkoios/references/workflows/documents/pdf/provision.json with document identity projectkoios.tasks.references.workflows.documents.pdf.provision and child task implement-effectful-owner-fixture; generate docs/tasks/projectkoios/references/workflows/documents/pdf/provision.md after owner authorization.
- Move any uncommitted flat-path draft into the semantic hierarchy before commit rather than retaining duplicate or alias task documents.
- Use a fresh References branch and worktree from exact main 7f259105406ad318b481ca92e0037b6609977886, separate from the OpenAlex provider lane.
- Keep implementation beneath experimental/references_workflow/python/src/references_workflow/documents/pdf/provision and focused tests beneath experimental/references_workflow/python/tests/references_workflow/documents/pdf/provision, using one conventional Python source/test layout and no duplicate predecessor packages.
- Use operation name projectkoios.references.document.reference.intake.provide-pdf@1 and implementation revision projectkoios.references.workflows.documents.pdf.provision.sqlite-sha256@1 with a real exact fixture artifact or source-bundle SHA-256.
- Bind exact Workflow EFFECTFUL selection, descriptor, manifest, bounds, error, payload, intent, outcome, validation, success-admission, and typed canonical serialization contracts from the pinned merged revisions.
- Retain a path-free intent-reference record limited to 4 KiB containing request and binding identity, collection and citekey, staged-document observation identity, document digest and size, source-observation identity, and opaque object-store and repository capability identities.
- Retain success-receipt, partial-effect error, and every-outcome attempt-evidence records limited to 8 KiB, 8 KiB, and 16 KiB respectively; Workflow payloads contain no source URL, path, stream, PDF bytes, credential, or live capability.
- Keep the actual ProvideReferencePdfRequest, source link, staged stream opener, and capabilities in owner storage or constructor-injected registries and revalidate staged-document SHA-256 and size before entry.
- Persist the exact canonical EffectfulTaskMethodIntent before operation entry and append immutable Workflow outcomes and owner observations in a durable SQLite fixture store.
- Derive one deterministic start key from operation and descriptor identity, object-store and repository capability identity, collection, citekey, and staged-document observation; same key and request digest replays retained evidence, while a changed digest rejects before effect.
- Map BOUND and ALREADY_BOUND to SUCCEEDED, RECEIVED_UNBOUND to FAILED_AFTER_APPLY, exact pre-entry rejection to REJECTED_BEFORE_EFFECT, conclusive no-entry absence to KNOWN_NOT_APPLIED, and insufficient or contradictory post-entry evidence to AMBIGUOUS.
- Make reconciliation query-only against the exact SHA-addressed PDF object, deterministic receipt row, and public collection-binding view for the reviewed SQLite and SHA-256 backends; reject backend substitution.
- Reconciliation may not invoke provision, receive, or bind actions and may not write, copy, append, delete, repair, roll back, promote, or automatically redispatch.
- Run focused crash, response-loss, restart, collision, substitution, ambiguity, reconciliation, cancellation, tamper, payload-containment, and staged-document revalidation tests plus the maintained full References validation and exact wheel smoke.

#### Acceptance

- Persist-before-entry, capability and authority revalidation, exact duplicate replay, changed-digest collision rejection, and descriptor or backend substitution rejection are proven deterministically.
- Crash-before-entry, crash after object receipt and before receipt-row retention, RECEIVED_UNBOUND binding conflict, response loss after success, durable restart, lease-expiry observation, ambiguous-state blocking, and query-only resolution are proven.
- BOUND and ALREADY_BOUND admit exact success evidence; RECEIVED_UNBOUND is retained as FAILED_AFTER_APPLY and admits no success output.
- Workflow tokens contain no source URL, raw path, PDF bytes, credentials, live capabilities, or provider data; all PDFs are synthetic local fixtures.
- AMBIGUOUS and FAILED_AFTER_APPLY block automatic redispatch, and any repair or new attempt requires a new attempt identity plus separate owner authorization.
- Ruff, formatting, strict Mypy, focused and full Pytest, experimental workflow checks, lock and generated-document checks, document workspace validation, exact wheel isolated-install smoke, and git diff checks pass.
- The fixture changes no Workflow core, provider transport, production CLI or API, document acceptance, rights grant, binding authority, release, deployment, or publication behavior.
- The authoritative owner task exists only at the semantic source and generated mirror paths and uses the exact dotted document and child identities named by this route.
- References main is exactly ecfffa59d67b0c3d390bac4faba106ef43390373 and contains merged PR #41 with parents 7f259105406ad318b481ca92e0037b6609977886 and 934090a13d0b3d16287c4e9798b2b92e548795b4.

#### Non-goals

- Create AssetType, retain an asset-named task alias, or rename the unrelated asset subsystem.
- Retain the rejected hyphen-concatenated task identity as an active alias or second authoritative task.
- Create a production worker, queue, scheduler, lease service, generic Workflow host, or mandatory Workflow dependency.
- Claim compiler-derived EFFECTFUL binding coverage; the merged fixture exercises exact runtime and SDK contracts through a manually declared fixture binding.
- Modify OpenAlex, metadata enrichment, provider transport, acquisition, or catalog-promotion behavior.
- Migrate ProvideReferencePdf into the fixture or change existing owner semantics without a separately proven minimal defect.
- Automatically retry, repair, delete, roll back, publish, release, or deploy.
- Use a real provider, network, credential, or non-synthetic PDF.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `coordinate-workflow-references-consumption` | `record-merged-consumption-baselines` | Establishes the exact merged provenance and completed predecessor evidence used by all routing decisions. |
| `coordinate-workflow-references-consumption` | `route-references-repin-acceptance` | Preserves the completed References repin and acceptance evidence without duplicating its owner work. |
| `coordinate-workflow-references-consumption` | `gate-effectful-owner-fixture` | Routes one exact References-owned ProvideReferencePdf fixture while preserving owner, effect, provider, and publication gates. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `record-merged-consumption-baselines` | One exact merged Workflow-to-References adoption chain and predecessor-evidence statement for downstream routing. | `route-references-repin-acceptance` | References predecessor main b2892fb5347696ff24586456c19f4b17315fac49. | The retained repin evidence must name the exact predecessor and merged revisions before a downstream owner fixture is routed. |
| `route-references-repin-acceptance` | Merged References revision 7f259105406ad318b481ca92e0037b6609977886 with validated Workflow and Project Koios provenance. | `gate-effectful-owner-fixture` | References main 7f259105406ad318b481ca92e0037b6609977886 with Workflow d4d9739a4c38f3516cbf616c8c671638e99e78cd and Project Koios e04fd9a715f3cd8546186fec7fb07bbda41238b1. | The owner fixture must target the merged and validated References dependency chain rather than combine effect policy with provenance changes. |
