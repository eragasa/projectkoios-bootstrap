<!-- Generated from specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json. -->

# Deliver Bootstrap EEA-4 adoption of the Project Koios Workflow engine

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json`](../../../../../../specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.bootstrap.integrations.workflow.engine-adoption`
- Document version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `387260aa151d5ac8ba191af8b3c635460fc5712aa43c0efe2db7fd63c34f03e8`

## Purpose

Reconcile the exact merged Workflow EEA-3 and References PDF-provision owner fixture, route the smallest missing EEA-4 contracts to their owners, deliver owner-specific work as serial pre-effect slices, and require a separate prospective operator authorization before exactly one local synthetic `%PDF-` owner effect. Workflow remains the engine owner, References remains the PDF-provision owner, and Bootstrap remains the application-composition owner.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.bootstrap.integrations.workflow.engine-adoption#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7249e8d31ab454c43944f15bb5aac89118fa8357ddf81f308e58eb84cf9be857` | 6034 |
| `repository-ownership-map` | maps/repositories.md | `4c0eb2c99b3b110a0b6ff9ff59b6614e20704202e8ec8d6c218ef8fa7a753f9d` | 10380 |
| `workflow-integration-architecture` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json | `9a99346f8861de42b66c29e1d3032fdae8afcaf30ed435b043d1261530e8976a` | 13961 |
| `reference-pilot-architecture` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json | `9558a5fb59705fd188bc785b1534081297e84a1d72c09cabe5af83e68d65d921` | 21538 |
| `predecessor-effect-contract` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json | `e4e6a3bf75a4a0ae6b1b22dea380ff16e0bf308e7e176a8956764f2f33f768f4` | 6947 |
| `predecessor-compiler-owner-route` | specs/json/tasks/projectkoios/bootstrap/routing/workflow/effectful/compiler/runtime/owner/acceptance.json | `33b2a56e8c038cf5598f82495cfb8bec63f02600e052386ecf4977e9cdf1ed80` | 15445 |
| `predecessor-references-owner-route` | specs/json/tasks/workflow-references-consumption-routing.json | `7be4301e0ecff0f98d9bf54b7ad256ae7985249bdbf56da3758c6f54c31d976f` | 22699 |

## Tasks

### `deliver-bootstrap-workflow-eea4-adoption` — Deliver Bootstrap Workflow EEA-4 adoption

Deliver the smallest exact joined path from Workflow EEA-3 and the References PDF-provision owner fixture through serial pre-effect owner slices and a separately authorized one-effect local pilot without moving Workflow or References semantics into Bootstrap.

- Value: `coordination`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Exact Workflow, References, and Bootstrap ownership and EEA-4 gap), `reference-pilot-architecture` (Exact Reference PDF provision EEA-4 composition and gates)

#### Inputs

- Workflow EEA-3 merge 55071544bbecc698d6284ef8259993fea39d6957 and tree ba34fb6abb514f63659c8300481788b24be878eb.
- References owner fixture merge ecfffa59d67b0c3d390bac4faba106ef43390373 and tree 8c71adce85d772797330fd81bfd466c90dc9ceae.
- The reconciled Bootstrap Workflow parent and Reference PDF provision EEA-4 architecture.

#### Outputs

- A reviewed owner-specific delivery chain for the one missing Workflow evidence-admission seam, References canonical and nominal adapters, and Bootstrap local composition.
- Joined pre-effect conformance with zero owner `start` calls.
- A separate prospective authorization gate and, only if approved, one bounded local synthetic `%PDF-` owner effect.

#### Changes

- Treat Workflow EEA-3 as the implemented engine baseline rather than recreating runtime identity, history, scheduling, or replay.
- Keep predecessor compiler/runtime and fake-adapter evidence separate from current EEA-4 owner integration.
- Deliver cross-repository implementation and verification serially so each later slice consumes reviewed exact public contracts from the prior owner.
- Separate software review, protected-effect authorization, and any later production-adoption decision.

#### Acceptance

- Every implementation responsibility has exactly one repository owner.
- No pre-effect slice calls owner `start` or invokes `ProvideReferencePdf.provide`.
- The eventual pilot uses compiler-emitted plan-owned bindings, EEA-3 runtime identities, unchanged References owner semantics, one Bootstrap generic-history adapter, and no duplicate authority.
- No release, deployment, publication, production adoption, or additional effect is implied by the one-effect pilot.

#### Non-goals

- Implement a second workflow engine, scheduler, owner-state classifier, attempt journal, or effect service in Bootstrap.
- Authorize another repository's mutation through this Bootstrap task document.
- Treat passing tests, technical review, or a retained outcome as operator authorization.

### `architecture-reconcile-exact-eea4-boundary` — Reconcile the exact EEA-4 architecture boundary

Replace the pre-EEA-3 assumptions in Bootstrap architecture with the exact merged Workflow EEA-3 and References owner-fixture contracts and identify only the remaining EEA-4 seams.

- Value: `clarity`
- Estimated size: `small`
- Requirements bindings: `workflow-integration-architecture` (Reconciled parent ownership and Workflow evidence-admission seam), `reference-pilot-architecture` (Reconciled owner adapters, Bootstrap composition, and one-effect gate), `predecessor-compiler-owner-route` (Immutable pre-EEA-3 compiler/runtime acceptance provenance)

#### Inputs

- Verified Bootstrap task context task-context:sha256:d03688d7f2d730f39734915483cadb5adf0e822b5beab5c87b349b2e8de659cd.
- Workflow merge 55071544bbecc698d6284ef8259993fea39d6957.
- References merge ecfffa59d67b0c3d390bac4faba106ef43390373.
- The predecessor compiler/runtime owner route and predecessor fake external-effect contract.

#### Outputs

- Current parent and Reference PDF provision architecture documents plus this serial EEA-4 task decomposition.

#### Changes

- Record that Workflow EEA-3 already owns deterministic occurrence and attempt identities, generic run history, nominal ports, the effectful engine, and pure replay.
- Require one Workflow pure exact owner-outcome evidence-admission seam for lost-response, owner-reconciliation, and owner-cancellation outcome linkage without owner calls.
- Require References canonical compiler selection and admission, nominal `InputMaterializer`, `TaskMethodHost`, and `OwnerRecordLoader`, and query-only outcome discovery around unchanged owner semantics and journal.
- Assign Bootstrap exact configuration, explicit grants, one local disposable generic-history adapter, lifecycle, wiring, and safe status projection.
- Order all future implementation and testing as serial pre-effect slices before a separate one-effect authorization request.

#### Acceptance

- Authoritative JSON is updated before generated Markdown and both remain byte-current.
- The documents preserve exact merge and tree identities and keep predecessor evidence distinct.
- The architecture authorizes no runtime implementation, owner `start`, synthetic or real effect, release, deployment, or publication.
- Architecture topology and applicable repository document checks pass.

#### Non-goals

- Modify Workflow or References.
- Implement runtime code or change dependencies.
- Request or exercise the local synthetic effect under the architecture task.

### `review-cross-owner-eea4-architecture` — Review cross-owner EEA-4 architecture

Obtain independent Workflow, References, and Bootstrap review of the exact EEA-4 seams and serial gates before any owner repository implementation.

- Value: `reviewability`
- Estimated size: `medium`
- Requirements bindings: `workflow-integration-architecture` (Cross-owner EEA-4 boundary), `reference-pilot-architecture` (Concrete owner composition)

#### Inputs

- The reconciled parent, pilot, and task architecture outputs.

#### Outputs

- A no-blocking-findings cross-owner architecture review with technical review kept separate from mutation and effect authorization.

#### Changes

- Workflow reviews only its pure evidence-admission API, existing history event reuse, and replay continuation.
- References reviews canonical selection, nominal adapters, outcome discovery, unchanged `ProvisionSemantics`, and attempt-journal authority.
- Bootstrap reviews configuration, grants, local history, lifecycle, wiring, containment, and status projection.
- Resolve every blocking ownership, nonexistent-contract, duplicate-authority, or false-evidence finding before implementation routing.

#### Acceptance

- No repository is assigned another owner's semantics.
- No proposed seam requires Workflow to call owner reconciliation or cancellation.
- No pre-effect step requires owner `start` or protected effect entry.
- Separate owner mutation authorization remains required for every implementation slice.

#### Non-goals

- Implement or authorize owner changes.
- Use operator effect approval as a substitute for technical review.

### `implementation-workflow-owner-outcome-evidence-admission` — Implement Workflow owner-outcome evidence admission

Implement in projectkoios-workflow one pure exact seam that validates already-retained owner outcome evidence for the unmatched EEA-3 intent and produces the existing append-ready outcome-link evidence without invoking any owner operation.

- Value: `capability`
- Estimated size: `medium`
- Requirements bindings: `workflow-integration-architecture` (Required Workflow pure evidence-admission seam)

#### Inputs

- A separately authorized Workflow owner task and clean worktree based on exact reviewed Workflow EEA-3.
- The accepted cross-owner EEA-4 architecture.
- Existing `OutcomeLinked`, retained-record, validation, success-admission, replay, and history repository contracts.

#### Outputs

- A stable or explicitly experimental Workflow API for exact owner-outcome evidence admission plus owner-free tests.

#### Changes

- Accept the admitted plan, verified run-history prefix ending in one unmatched intent, exact plan-owned binding, retained intent, retained outcome, and opaque owner references.
- Validate exact occurrence, attempt, intent, outcome, kind, binding, plan membership, and reference correlation through existing Workflow contracts.
- Return the existing exact `OutcomeLinked` candidate for generic compare-and-append; do not add another outcome event or persistence authority.
- Reject an already linked outcome, absent intent fence, substituted record, mismatched reference, or owner evidence for another attempt.
- Call no host `prepare` or `start`, no owner loader discovery, no reconciliation, no cancellation, and no repository mutation from the pure seam.

#### Acceptance

- The seam is deterministic, I/O-free, and reuses the existing EEA-3 event and replay model.
- Lost-response, owner-reconciliation, and owner-cancellation retained outcomes can all be represented without Workflow knowing how they were produced.
- No owner-state classifier, automatic retry, higher attempt ordinal, queue, lease, or second coordinator is introduced.

#### Non-goals

- Implement References discovery or adapters in Workflow.
- Supersede an already linked ambiguous outcome in the first EEA-4 slice.
- Invoke a synthetic or real owner effect.

### `testing-workflow-owner-outcome-evidence-admission` — Verify Workflow owner-outcome evidence admission

Verify the new Workflow seam against EEA-3 history and replay with independent literal oracles and zero owner calls.

- Value: `verification`
- Estimated size: `medium`
- Requirements bindings: `workflow-integration-architecture` (Pure seam validation and exclusions)

#### Inputs

- The Workflow evidence-admission implementation and accepted architecture.
- The applicable Workflow owner test and validation policies.

#### Outputs

- Workflow owner validation evidence for every outcome kind, exact linkage, fail-closed substitutions, and replay continuation.

#### Changes

- Test all five existing owner outcomes against one exact unmatched intent and literal expected `OutcomeLinked` fields.
- Test lost-response, reconciliation-produced, and cancellation-produced retained-record provenance as opaque equivalent inputs.
- Reject alternate plan, binding, occurrence, attempt, intent, outcome, kind, owner reference, and already-linked history.
- Prove the seam performs no repository, host, owner loader, reconciliation, cancellation, provider, or effect call.
- Prove appended evidence is accepted by existing pure replay and only `SUCCEEDED` can proceed through existing success admission.

#### Acceptance

- Focused and full Workflow validation, formatting, typing, build, isolated install, generated-document, and diff checks pass at exact revisions.
- The tests use independent literal expectations and do not copy owner classification semantics.
- The result makes no production, deployment, or effect claim.

#### Non-goals

- Test References SQL, `ProvisionSemantics`, or provider behavior.
- Call owner `start` or another protected operation.

### `implementation-references-canonical-selection-admission` — Implement References canonical selection and admission

Implement the smallest References-owned path from the canonical PDF-provision Task and method to exact Workflow compiler selection and exact admitted plan-owned binding.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `reference-pilot-architecture` (Canonical compiler selection and admission)

#### Inputs

- A separately authorized References owner task and clean worktree based on exact reviewed owner fixture lineage.
- The verified Workflow evidence-admission artifact and exact EEA-3 compiler interfaces.
- The accepted Reference PDF provision architecture.

#### Outputs

- References canonical selector, post-compile admission, and pre-effect conformance tests.

#### Changes

- Produce only canonical task identity, EFFECTFUL method-boundary identity, existing descriptor, and existing manifest.
- Admit only the exact compiler-emitted binding with exact derived fields and object-identity membership in the admitted plan.
- Reject every source, selection, binding, plan, transition, descriptor, manifest, implementation, request-role, staged-target, and source-observation substitution.
- Preserve historical synthetic fixture identities and attempts unchanged and failing closed.

#### Acceptance

- Only `WorkflowCompiler` output reaches the selected owner adapter boundary.
- No receipt, binding, storage, observation, journal, `ProvisionSemantics`, reconciliation, or cancellation behavior changes.
- No owner host invocation or effect entry occurs.

#### Non-goals

- Alias or migrate the manual historical binding.
- Implement Bootstrap wiring or execute owner preparation or start.

### `testing-references-canonical-selection-admission` — Verify References canonical selection and admission

Verify exact canonical compiler selection, binding admission, and immutable historical-identity rejection before nominal owner adapters are implemented.

- Value: `verification`
- Estimated size: `medium`
- Requirements bindings: `reference-pilot-architecture` (Fail-closed canonical admission)

#### Inputs

- The References selector and admission implementation.
- Exact compatible Workflow compiler artifacts.

#### Outputs

- References pre-effect compiler and plan-admission evidence.

#### Changes

- Assert literal canonical selection fields and exact descriptor and manifest identities.
- Assert exact plan-owned binding membership and every derived field.
- Exercise all substitution partitions and historical fixture incompatibility.
- Assert zero owner host, attempt-store mutation, staged-stream, provider, and effect calls.

#### Acceptance

- Focused and full applicable References checks pass with no owner effect.
- Tests use compiler output rather than direct binding construction.
- The exact accepted artifacts are recorded for the next serial slice.

#### Non-goals

- Test the owner host or `ProvisionSemantics` as part of compiler admission.
- Execute a synthetic PDF.

### `implementation-references-workflow-adapters` — Implement References Workflow nominal and discovery adapters

Implement References-owned `InputMaterializer`, `TaskMethodHost`, `OwnerRecordLoader`, and query-only outcome discovery around the unchanged PDF-provision owner fixture.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `reference-pilot-architecture` (Nominal adapter and query-only discovery contracts)

#### Inputs

- The verified canonical References selection and admission artifact.
- The verified Workflow evidence-admission API and EEA-3 nominal ports.
- The unchanged owner fixture at the reviewed References lineage.

#### Outputs

- References nominal adapters and explicit absent-or-exact outcome discovery suitable for joined pre-effect composition.

#### Changes

- Materialize the exact bounded owner intent-reference payload from application inputs and opaque grants without opening staged bytes.
- Adapt Workflow `prepare` and `start` to the existing `ReferenceDocumentProvisionHost` while preserving exact binding and retained record correlation.
- Load exact retained intents and outcomes by opaque owner reference from the existing attempt journal.
- Discover an exact retained outcome for an unmatched intent without calling `prepare`, `start`, `reconcile`, or `cancel_before_entry` and without classifying SQL or backend state.
- Keep `ProvisionSemantics`, stable start behavior, authority checks, attempt journal, reconciliation, cancellation, and provider composition unchanged.

#### Acceptance

- Every adapter is nominal and bound to the exact compiler-emitted binding.
- Absent discovery remains unavailable evidence and is never inferred as an owner outcome.
- No second owner attempt ledger or duplicate classifier is introduced.
- Implementation tests can stop before the public `TaskMethodHost.start` boundary.

#### Non-goals

- Invoke `ProvideReferencePdf.provide` under this implementation slice.
- Move owner adapters into Bootstrap or Workflow.
- Supersede a generic history outcome already linked to the attempt.

### `testing-references-workflow-adapters-pre-effect` — Verify References Workflow adapters before effect

Verify the References materializer, host binding, retained-record loader, and outcome discovery without calling owner `start`, reconciliation, cancellation, or the PDF effect.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `reference-pilot-architecture` (Pre-effect adapter validation and zero-start gate)

#### Inputs

- The References nominal and discovery adapters.
- Sanitized retained owner records and isolated disposable attempt stores.
- The applicable Project Koios Python test policy.

#### Outputs

- References pre-effect adapter evidence with independent literal oracles and asserted zero owner-entry calls.

#### Changes

- Test exact materialized payload fields, bounds, containment, and grant correlation.
- Test exact host binding and `prepare` registration in an isolated attempt store while instrumenting `start` as forbidden.
- Test loader and discovery against exact retained intent, cancellation outcome, reconciliation outcome, lost-response outcome, absent evidence, and substituted references using sanitized journal fixtures.
- Assert discovery never calls owner operations or runs `ProvisionSemantics` as a second classifier.
- Run required owner layout, focused and full tests, formatting, typing, builds, isolated install, generated-document, and diff checks.

#### Acceptance

- No test calls `TaskMethodHost.start`, `ReferenceDocumentProvisionHost.start`, `reconcile`, `cancel_before_entry`, or `ProvideReferencePdf.provide`.
- The existing owner semantics and attempt-journal tests remain unchanged and passing.
- All payloads and evidence remain synthetic, bounded, and path-free.

#### Non-goals

- Exercise live owner effect outcomes.
- Infer production correctness from adapter fixtures.

### `implementation-bootstrap-eea4-composition` — Implement Bootstrap EEA-4 composition

Implement Bootstrap-owned exact configuration, explicit grants, one local disposable generic-history adapter, process lifecycle, Workflow and References wiring, and safe status projection.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Bootstrap configuration, grants, local history, lifecycle, and status ownership), `reference-pilot-architecture` (Exact owner wiring and containment)

#### Inputs

- Verified exact Workflow and References artifacts from the preceding serial slices.
- The accepted Bootstrap ownership boundary.
- A separately authorized Bootstrap implementation task.

#### Outputs

- A local bounded Bootstrap composition that is independently testable before owner effect entry.

#### Changes

- Admit exact Workflow, SDK, Mothership, References, and application revisions or artifacts at startup.
- Require explicit operator initiation, application grant, attempt authorization reference, and a separately absent-by-default effect-entry grant.
- Implement one local single-caller `RunHistoryRepository` adapter with exact compare-and-append, bounded load, exact readback, explicit artifact location, and deterministic cleanup; create no repository-tracked or service-wide runtime database.
- Wire only public or explicitly accepted Workflow and References boundaries and keep owner private SQL, storage, observer, and classifier code outside Bootstrap.
- Project exact technical and owner status identities without raw paths, PDF bytes, credentials, capabilities, private requests, or owner evidence bodies.
- Fail closed on dirty or incompatible source evidence, missing grants, malformed payloads, substituted records, unavailable adapters, and shutdown errors.

#### Acceptance

- Bootstrap starts and stops the pre-effect composition deterministically and removes disposable local state.
- No Bootstrap code implements scheduling, occurrence or attempt derivation, outcome classification, retry, reconciliation, owner cancellation policy, or owner journal storage.
- The effect-entry grant is absent and owner `start` is unreachable in default and pre-effect test configurations.

#### Non-goals

- Create a daemon, queue, worker fleet, persistent runtime database, or second workflow service.
- Wire browser or Pi actions directly to owner effects.
- Execute a synthetic or real PDF effect.

### `testing-bootstrap-eea4-composition-pre-effect` — Verify Bootstrap EEA-4 composition before effect

Verify configuration, grants, local history, lifecycle, containment, wiring, and status projection with fake or forbidden-start owner boundaries.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Bootstrap pre-effect acceptance)

#### Inputs

- The Bootstrap composition implementation.
- Exact compatible Workflow and References artifacts and sanitized fixtures.

#### Outputs

- Bootstrap pre-effect unit, application, lifecycle, and containment evidence.

#### Changes

- Test exact artifact admission and all revision, binding, plan, payload, grant, history, owner-reference, and retained-record substitution failures.
- Test compare-and-append, exact readback, indeterminacy, restart from disposable history, shutdown, cleanup, and absence of repository-tracked state.
- Test safe status envelopes with independent expected JSON and no sensitive or owner-private fields.
- Instrument every owner start, reconciliation, cancellation, provider, and staged-stream boundary as forbidden.

#### Acceptance

- Applicable Bootstrap Python, TypeScript, schema, generated-document, lifecycle, and staged-snapshot checks pass.
- No test requires private data, network, ambient session state, or an owner effect.
- No duplicate owner journal, scheduler, retry policy, or classifier is present.

#### Non-goals

- Use browser success as proof of Workflow or References semantics.
- Call owner `start` or prepare the one-effect authorization request before joined conformance.

### `testing-joined-eea4-pre-effect-conformance` — Verify joined EEA-4 pre-effect conformance

Verify the exact canonical compiler-to-Workflow-to-References-to-Bootstrap path through owner preparation, evidence admission, replay, and status projection while proving zero owner `start` calls.

- Value: `risk-reduction`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Serial joined pre-effect gate), `reference-pilot-architecture` (Exact pre-effect composition sequence)

#### Inputs

- The serially verified Workflow, References, and Bootstrap artifacts.
- Exact compatible revisions and one sanitized owner request and staged observation identity.
- A no-blocking-findings implementation review for the three owner slices.

#### Outputs

- Joined pre-effect conformance evidence ready for an independent protected-effect authorization review.

#### Changes

- Compile the canonical PDF-provision source and admit the exact plan-owned binding.
- Run EEA-3 through occurrence selection, materialization, attempt derivation, exact owner `prepare`, and generic intent linkage in isolated disposable stores.
- Use sanitized already-retained non-effect outcome records to exercise query-only discovery, the pure Workflow evidence-admission seam, generic compare-and-append, replay, pause, and safe status projection.
- Exercise every task, method, selection, binding, plan, transition, descriptor, manifest, occurrence, attempt, intent, outcome, owner reference, revision, request, staged-target, and source substitution through public boundaries.
- Capture exact artifacts, commands, fixtures, owner and generic journal evidence, zero-start instrumentation, cleanup, and clean-worktree status.

#### Acceptance

- The canonical plan member reaches the real References `prepare` boundary unchanged and the exact intent is linked.
- The retained non-effect outcome is admitted and replayed without owner operation invocation.
- Every substitution fails closed and the owner `start` count is exactly zero.
- No PDF bytes are opened, received, stored, or bound and no provider, reconciliation, or cancellation call occurs.

#### Non-goals

- Call owner `start` or `ProvideReferencePdf.provide`.
- Use a real or synthetic PDF effect before prospective authorization.
- Claim production readiness.

### `review-eea4-pre-effect-evidence` — Review EEA-4 pre-effect evidence

Independently review the owner implementations and joined zero-start evidence before any protected-effect request is presented.

- Value: `reviewability`
- Estimated size: `large`
- Requirements bindings: `reference-pilot-architecture` (Pre-effect review and prospective request contents)

#### Inputs

- Workflow, References, Bootstrap, and joined pre-effect diffs and validation evidence.
- Exact source revisions, package artifacts, commands, cleanup records, and clean-worktree evidence.

#### Outputs

- A no-blocking-findings pre-effect review and one exact prospective effect request package.

#### Changes

- Review aliasing, private imports, capability and path leakage, duplicate storage, confused deputy, retry, outcome inference, response-loss, cancellation, shutdown, and cleanup risks.
- Confirm every pre-effect suite instrumented owner `start` as forbidden and observed exactly zero calls.
- Prepare but do not approve or execute the exact one-effect request.

#### Acceptance

- All blocking technical findings are resolved before the request reaches the operator.
- The request names exact revisions and artifacts, one `%PDF-` fixture digest and byte count, one request target, grants, command, expected local effects, cleanup, stop conditions, and recovery limits.
- Review outcome remains separate from operator authorization.

#### Non-goals

- Authorize or execute the effect.
- Merge, release, deploy, or publish.

### `review-authorize-one-local-synthetic-pdf-effect` — Authorize one local synthetic PDF effect

Present a prospective operator decision for exactly one local synthetic `%PDF-` owner effect after all pre-effect evidence is reviewed.

- Value: `safety`
- Estimated size: `small`
- Requirements bindings: `bootstrap-agent-boundary` (Protected-operation authorization boundary), `reference-pilot-architecture` (Exactly one local synthetic effect gate)

#### Inputs

- The no-blocking-findings cross-owner architecture and pre-effect implementation reviews.
- Joined pre-effect conformance proving canonical prepare, exact linkage, substitution rejection, replay, cleanup, and zero owner starts.
- The exact fixture bytes, SHA-256, byte count, collection and citekey target, grants, worktrees, commands, expected receipt and binding changes, cleanup, stop conditions, and recovery limits.

#### Outputs

- An explicit operator decision that either authorizes exactly one named local synthetic owner start or declines it.

#### Changes

- State that authorization is prospective, bounded to the named artifacts and command, and cannot be inferred from technical review.
- State whether query-only outcome discovery and, if needed, one explicitly bounded owner reconciliation query are included as recovery operations; neither permits another owner start.
- Exclude cancellation after start claim, automatic retry, a second attempt, another fixture, network access, release, deployment, and publication.

#### Acceptance

- No effect begins before an explicit affirmative operator decision.
- The authorization is invalidated by any revision, artifact, fixture, target, grant, command, or worktree change.
- Declining the request leaves the reviewed pre-effect software evidence complete without an effect claim.

#### Non-goals

- Treat architecture or code review as authorization.
- Authorize more than one owner start or any production effect.

### `implementation-execute-one-local-synthetic-pdf-effect` — Execute one authorized local synthetic PDF effect

If explicitly authorized, execute exactly one named local synthetic `%PDF-` owner start through the reviewed EEA-4 public composition and retain exact evidence without a second start.

- Value: `risk-reduction`
- Estimated size: `medium`
- Requirements bindings: `reference-pilot-architecture` (One-effect execution and response-loss behavior)

#### Inputs

- The explicit unexpired operator authorization for the exact named effect.
- The exact reviewed Workflow, References, and Bootstrap artifacts and clean worktrees.
- The exact synthetic fixture, target, grants, command, cleanup, and stop conditions.

#### Outputs

- One bounded local execution record containing exact Workflow generic history, References owner evidence, safe Bootstrap status, cleanup, and final worktree state.

#### Changes

- Cross `TaskMethodHost.start` at most once and never call it again after possible entry, timeout, response loss, process interruption, or ambiguous technical state.
- If the direct response is lost, use only the specifically authorized query-only discovery and optional bounded reconciliation query, then admit exact retained evidence through the pure Workflow seam.
- Replay retained evidence without owner invocation and project safe status.
- Stop immediately on incompatible artifacts, substituted inputs, missing grants, unexpected target mutation, unavailable evidence, cleanup failure, or any condition outside the authorization.

#### Acceptance

- The owner `start` call count is exactly one or zero if the operation stops before entry; it is never greater than one.
- Every retained record and generic link has exact binding, occurrence, attempt, intent, outcome, and owner-reference correlation.
- No network, credential, private document, provider data, second attempt, repair, rollback, release, deployment, or publication occurs.
- Cleanup and final clean-worktree evidence are recorded.

#### Non-goals

- Exercise every owner outcome through live effects.
- Claim exactly-once behavior, production readiness, or arbitrary-document support.
- Reuse the authorization for another effect.

### `review-one-effect-evidence-and-close-eea4` — Review one-effect evidence and close EEA-4

Review the exact one-effect evidence, close all findings, and state the bounded EEA-4 conclusion without authorizing production adoption.

- Value: `reviewability`
- Estimated size: `medium`
- Requirements bindings: `workflow-integration-architecture` (Bounded EEA-4 claims and production exclusions), `reference-pilot-architecture` (One-effect evidence and nonclaims)

#### Inputs

- The authorized execution record or the documented pre-entry stop record.
- Exact retained owner and generic evidence, status projection, cleanup, validation, and worktree state.

#### Outputs

- A final technical review outcome and bounded EEA-4 evidence statement.
- Any justified prospective production or broader-effect work routed separately to its owner with new authorization.

#### Changes

- Verify the one-start ceiling, exact correlation, replay without owner invocation, containment, cleanup, and absence of unauthorized side effects.
- Resolve every finding by fixing within authorized scope, attaching it to existing owner work, requesting authority for justified new owner work, or explicitly closing it untracked.
- Keep release, deployment, publication, provider execution, and production adoption as separate future decisions.

#### Acceptance

- No blocking finding or deferred local decision remains.
- The final statement distinguishes pre-effect software evidence, the one authorized local effect, owner semantics, Workflow semantics, Bootstrap composition, and operator authorization.
- No additional owner effect is executed during review.

#### Non-goals

- Approve production adoption, release, deployment, publication, or another effect.
- Generalize the pilot into a workflow service or arbitrary References host.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `deliver-bootstrap-workflow-eea4-adoption` | `architecture-reconcile-exact-eea4-boundary` | Establishes the exact merged baselines, missing seams, owner boundaries, and serial gates. |
| `deliver-bootstrap-workflow-eea4-adoption` | `review-cross-owner-eea4-architecture` | Provides independent owner review before implementation routing. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-workflow-owner-outcome-evidence-admission` | Adds the only missing Workflow EEA-4 seam without owner calls. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-workflow-owner-outcome-evidence-admission` | Verifies the Workflow seam before downstream owner adapters consume it. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-references-canonical-selection-admission` | Connects canonical References source to exact compiler-owned plan evidence. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-references-canonical-selection-admission` | Verifies compiler and plan admission before runtime adapters. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-references-workflow-adapters` | Provides the owner-owned nominal materializer, host, loader, and discovery adapters. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-references-workflow-adapters-pre-effect` | Verifies owner adapters with an explicit zero-start gate. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-bootstrap-eea4-composition` | Adds application configuration, grants, local history, lifecycle, wiring, and safe projection. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-bootstrap-eea4-composition-pre-effect` | Verifies Bootstrap composition without owner entry. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-joined-eea4-pre-effect-conformance` | Proves the exact joined path through prepare, linkage, evidence admission, and replay with zero starts. |
| `deliver-bootstrap-workflow-eea4-adoption` | `review-eea4-pre-effect-evidence` | Reviews all pre-effect evidence and prepares the prospective protected-operation request. |
| `deliver-bootstrap-workflow-eea4-adoption` | `review-authorize-one-local-synthetic-pdf-effect` | Separates operator authorization from technical review. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-execute-one-local-synthetic-pdf-effect` | Executes at most one exact authorized local owner start. |
| `deliver-bootstrap-workflow-eea4-adoption` | `review-one-effect-evidence-and-close-eea4` | Closes the bounded EEA-4 evidence without production-adoption claims. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `architecture-reconcile-exact-eea4-boundary` | Current parent and Reference PDF provision architecture documents plus this serial EEA-4 task decomposition. | `review-cross-owner-eea4-architecture` | The reconciled parent, pilot, and task architecture outputs. | Owner review requires the exact current architecture rather than predecessor assumptions. |
| `review-cross-owner-eea4-architecture` | A no-blocking-findings cross-owner architecture review with technical review kept separate from mutation and effect authorization. | `implementation-workflow-owner-outcome-evidence-admission` | The accepted cross-owner EEA-4 architecture. | Workflow implements the smallest missing public seam first. |
| `implementation-workflow-owner-outcome-evidence-admission` | A stable or explicitly experimental Workflow API for exact owner-outcome evidence admission plus owner-free tests. | `testing-workflow-owner-outcome-evidence-admission` | The Workflow evidence-admission implementation and accepted architecture. | Downstream owners must consume a verified exact Workflow boundary. |
| `testing-workflow-owner-outcome-evidence-admission` | Workflow owner validation evidence for every outcome kind, exact linkage, fail-closed substitutions, and replay continuation. | `implementation-references-canonical-selection-admission` | The verified Workflow evidence-admission artifact and exact EEA-3 compiler interfaces. | References selection targets the exact verified Workflow artifact chain. |
| `implementation-references-canonical-selection-admission` | References canonical selector, post-compile admission, and pre-effect conformance tests. | `testing-references-canonical-selection-admission` | The References selector and admission implementation. | Canonical compiler admission must pass before runtime adapters are written. |
| `testing-references-canonical-selection-admission` | References pre-effect compiler and plan-admission evidence. | `implementation-references-workflow-adapters` | The verified canonical References selection and admission artifact. | Nominal adapters must bind only to the verified plan-owned compiler output. |
| `implementation-references-workflow-adapters` | References nominal adapters and explicit absent-or-exact outcome discovery suitable for joined pre-effect composition. | `testing-references-workflow-adapters-pre-effect` | The References nominal and discovery adapters. | References adapters require owner-local zero-start verification before Bootstrap wiring. |
| `testing-references-workflow-adapters-pre-effect` | References pre-effect adapter evidence with independent literal oracles and asserted zero owner-entry calls. | `implementation-bootstrap-eea4-composition` | Verified exact Workflow and References artifacts from the preceding serial slices. | Bootstrap composes only reviewed public owner artifacts. |
| `implementation-bootstrap-eea4-composition` | A local bounded Bootstrap composition that is independently testable before owner effect entry. | `testing-bootstrap-eea4-composition-pre-effect` | The Bootstrap composition implementation. | Bootstrap must pass owner-free lifecycle and containment checks before joined conformance. |
| `testing-bootstrap-eea4-composition-pre-effect` | Bootstrap pre-effect unit, application, lifecycle, and containment evidence. | `testing-joined-eea4-pre-effect-conformance` | The serially verified Workflow, References, and Bootstrap artifacts. | Joined conformance begins only after every owner-specific pre-effect slice passes. |
| `testing-joined-eea4-pre-effect-conformance` | Joined pre-effect conformance evidence ready for an independent protected-effect authorization review. | `review-eea4-pre-effect-evidence` | Workflow, References, Bootstrap, and joined pre-effect diffs and validation evidence. | The effect request must be based on complete zero-start evidence. |
| `review-eea4-pre-effect-evidence` | A no-blocking-findings pre-effect review and one exact prospective effect request package. | `review-authorize-one-local-synthetic-pdf-effect` | The no-blocking-findings cross-owner architecture and pre-effect implementation reviews. | The operator receives one exact request only after technical findings are resolved. |
| `review-authorize-one-local-synthetic-pdf-effect` | An explicit operator decision that either authorizes exactly one named local synthetic owner start or declines it. | `implementation-execute-one-local-synthetic-pdf-effect` | The explicit unexpired operator authorization for the exact named effect. | Protected owner entry cannot be inferred from architecture, implementation, tests, or review. |
| `implementation-execute-one-local-synthetic-pdf-effect` | One bounded local execution record containing exact Workflow generic history, References owner evidence, safe Bootstrap status, cleanup, and final worktree state. | `review-one-effect-evidence-and-close-eea4` | The authorized execution record or the documented pre-entry stop record. | The bounded EEA-4 conclusion follows independent review of the exact authorized execution evidence. |
