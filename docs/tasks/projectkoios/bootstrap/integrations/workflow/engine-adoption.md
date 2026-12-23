<!-- Generated from specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json. -->

# Deliver Bootstrap EEA-4 adoption of the Project Koios Workflow engine

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json`](../../../../../../specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.bootstrap.integrations.workflow.engine-adoption`
- Document version: `0.2.2`
- Status: **Draft**
- Source SHA-256: `fe505109b4cf27023bc5c16e61f2f9ffef0c7ac69849be81626979fb375093bf`

## Purpose

Reconcile Workflow EEA-3, the current exact References package baseline, and the historical PDF-provision owner fixture; route the missing EEA-4 Workflow preparation and final start-authorization admission, source-authoring, owner-registration, and history-admission contracts to their owners; deliver serial pre-effect slices; and require a separate affirmative prospective authorization before exactly one local synthetic `%PDF-` owner effect. Workflow remains the engine and generic-history semantics owner, References remains the PDF-provision and canonical Task-source owner, and Bootstrap remains the application-composition, concrete authorization-admission adapter, and repository-adapter owner.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.bootstrap.integrations.workflow.engine-adoption#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7249e8d31ab454c43944f15bb5aac89118fa8357ddf81f308e58eb84cf9be857` | 6034 |
| `repository-ownership-map` | maps/repositories.md | `4c0eb2c99b3b110a0b6ff9ff59b6614e20704202e8ec8d6c218ef8fa7a753f9d` | 10380 |
| `workflow-integration-architecture` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json | `62b1085fd1738c37acd0b1cfa058c4b2b586dd3aafe8380946f3a1618413c2b1` | 21554 |
| `reference-pilot-architecture` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json | `203438434ab1696c26deac6637204335c281ce8f31e732ffe8e75069f89e2cf1` | 30928 |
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
- Current References PR #42 merge d9bf7d044eb7b9aad3cb1276f3925652d9a21622 and tree 044998889e0ec428efbe4f8eef194bf8bf92baa2, to be revalidated against the then-current exact implementation artifact.
- Historical References owner fixture merge ecfffa59d67b0c3d390bac4faba106ef43390373 and tree 8c71adce85d772797330fd81bfd466c90dc9ceae.
- The reconciled Bootstrap Workflow parent and Reference PDF provision EEA-4 architecture.

#### Outputs

- A reviewed owner-specific delivery chain for Workflow nominal preparation and final start-authorization admission, pure evidence validation, and public history append orchestration, References canonical Task-source authoring and nominal adapters, and Bootstrap local authorization and history adapters plus composition.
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
- Requirements bindings: `workflow-integration-architecture` (Reconciled parent ownership and Workflow pre-start and evidence-admission seams), `reference-pilot-architecture` (Reconciled owner adapters, Bootstrap composition, and one-effect gate), `predecessor-compiler-owner-route` (Immutable pre-EEA-3 compiler/runtime acceptance provenance)

#### Inputs

- Verified Bootstrap task context task-context:sha256:23d9195c093bb9ea45bcc252384a01168fb5992fb1dabc8b1e0977952ae7675f.
- Workflow merge 55071544bbecc698d6284ef8259993fea39d6957.
- Current References PR #42 merge d9bf7d044eb7b9aad3cb1276f3925652d9a21622 and historical fixture merge ecfffa59d67b0c3d390bac4faba106ef43390373.
- The predecessor compiler/runtime owner route and predecessor fake external-effect contract.

#### Outputs

- Current parent and Reference PDF provision architecture documents plus this serial EEA-4 task decomposition.

#### Changes

- Record that Workflow EEA-3 already owns deterministic occurrence and attempt identities, generic run history, nominal ports, the effectful engine, and pure replay.
- Require Workflow nominal closed preparation/start-eligibility and final start-authorization-admission results with a pre-start engine branch, pure exact owner-outcome validation, plus a public Workflow operation that constructs the full `HistoryEvent` and owns compare-and-append, conflict, indeterminate, and exact-readback orchestration without owner classification or discovery.
- Require References admission of the then-current exact artifact, canonical PDF-provision Task-source authoring and validation with source-derived identities, compiler selection and admission, nominal `InputMaterializer`, `TaskMethodHost`, and `OwnerRecordLoader`, durable prepare-registration evidence, derivation of Workflow's closed owner disposition, entry-time state and authorization recheck, and query-only outcome discovery around unchanged owner semantics and journal.
- Assign Bootstrap exact configuration, explicit grants, the concrete final start-authorization-admission adapter and grant lifecycle, one local disposable generic-history adapter, lifecycle, wiring, and safe status projection.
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

- Workflow reviews the nominal closed preparation/start-eligibility and final start-authorization-admission results, exact correlation validation and pre-start engine branch, zero-public-start partitions, pure evidence validation, public complete-event construction and append/readback orchestration, existing history event reuse, and replay continuation.
- References reviews current-artifact admission, canonical Task-source authoring, source-derived identities, selection, the owner implementation of Workflow's closed preparation disposition, nominal adapters, durable new-registration evidence, zero-start duplicate handling, outcome discovery, unchanged `ProvisionSemantics`, and attempt-journal authority.
- Bootstrap reviews configuration, grants, the concrete current-grant authorization-admission adapter and lifecycle, local history, wiring, containment, and status projection.
- Resolve every blocking ownership, nonexistent-contract, duplicate-authority, or false-evidence finding before implementation routing.

#### Acceptance

- No repository is assigned another owner's semantics.
- No proposed seam requires Workflow to call owner reconciliation or cancellation.
- No pre-effect step requires owner `start` or protected effect entry.
- Separate owner mutation authorization remains required for every implementation slice.

#### Non-goals

- Implement or authorize owner changes.
- Use operator effect approval as a substitute for technical review.

### `implementation-workflow-owner-outcome-evidence-admission` — Implement Workflow pre-start authorization and owner-evidence admission

Implement in projectkoios-workflow nominal closed preparation/start-eligibility and final start-authorization-admission contracts with one engine branch before public owner start, pure exact validation of already-retained owner outcome evidence, and one public Workflow-owned operation that constructs and appends the complete generic history event with closed conflict, indeterminate, and exact-readback behavior.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Required Workflow pre-start and evidence-admission seams)

#### Inputs

- A separately authorized Workflow owner task and clean worktree based on exact reviewed Workflow EEA-3.
- The accepted cross-owner EEA-4 architecture.
- Existing `TaskMethodHost.prepare` and `start`, correlation-only `AuthorizationReference`, `RetainedIntent`, `HistoryAppendStatus`, `OutcomeLinked`, retained-record, validation, success-admission, replay, and history repository contracts.

#### Outputs

- Stable or explicitly experimental Workflow APIs for nominal closed preparation and final start-authorization admission, pure exact owner-outcome validation, and public complete-history-event admission plus non-effecting fake-host and authorization-adapter tests.

#### Changes

- Add a nominal closed preparation/start-eligibility result, returned by `prepare` or one immediately following final query-only eligibility operation, that carries the exact `RetainedIntent` plus a durable owner-supplied start disposition.
- Represent newly registered and pristine, existing or duplicate, prior owner start claim, prior owner entry, prior owner outcome, and indeterminate owner evidence as closed nominal dispositions; do not encode freshness only in an opaque reference or use exceptions as policy branches.
- Add a final non-effecting Workflow-facing start-authorization-admission port and closed result with `ADMITTED`, `NOT_ADMITTED_OR_STALE`, and `INDETERMINATE` families. The application or authority owner supplies the concrete adapter and evaluates current grants at invocation time.
- Correlate the authorization result exactly to run, plan-owned binding, occurrence, attempt, retained intent, and `AuthorizationReference`; keep `AuthorizationReference` correlation-only, expose no credential, and reject substituted or reusable admission results.
- Invoke final authorization admission immediately before public start. Map missing, revoked, or expired grants to `NOT_ADMITTED_OR_STALE`, unavailable or failed checks to `INDETERMINATE`, and never use a preflight-only application check as proof at the later start boundary.
- After generic intent linkage, call public `TaskMethodHost.start` only when the append was directly `APPENDED`, the exact preparation disposition is newly registered and pristine, and the immediately evaluated final authorization result is `ADMITTED`.
- For every other owner disposition, `NOT_ADMITTED_OR_STALE` or `INDETERMINATE` authorization result, or lost, idempotent, conflict, or indeterminate generic-link result, return `WAITING_FOR_OWNER_EVIDENCE` or another closed technical result before public start with exactly zero `TaskMethodHost.start` calls.
- Keep restart fenced by retained generic history. A retained intent link never turns an earlier preparation result into another start opportunity.
- Treat preparation readiness and application authorization admission as evidence rather than owner authority. The owner adapter must recheck its exact state and authority at actual entry.
- Accept the admitted plan, verified run-history prefix ending in one unmatched intent, exact plan-owned binding, retained intent, retained outcome, and opaque owner references for external outcome admission.
- Keep owner-outcome validation deterministic and I/O-free, validate every exact correlation through existing Workflow contracts, and reuse the existing `OutcomeLinked` body without adding another outcome event or persistence authority.
- Add a public Workflow-owned operation that derives the exact body, history key, expected head, event key, contiguous sequence, predecessor identity, and complete `HistoryEvent`, invokes `RunHistoryRepository.compare_and_append`, and resolves appended, idempotent, conflict, indeterminate, and exact-readback outcomes.
- Workflow performs no owner-outcome discovery, journal interpretation, reconciliation, or cancellation. When the separate eligibility-operation shape is selected, Workflow invokes only that nominal query-only port and consumes its closed result. Bootstrap supplies the concrete repository adapter but never constructs generic history envelopes or interprets append status.

#### Acceptance

- The engine reaches public `TaskMethodHost.start` exactly once only for direct-new generic linkage, newly registered and pristine owner disposition, and an immediately evaluated, exactly correlated final authorization result of `ADMITTED`; all other partitions stop with exactly zero public starts.
- The preparation and final authorization results are nominal, closed, exact, and auditable without inspecting opaque-reference contents; `AuthorizationReference` remains correlation-only, application grant evaluation stays application-owned, and owner semantics and entry-time recheck remain owner-controlled.
- The outcome validator is deterministic and I/O-free; the public admission operation alone owns complete event construction and generic-history append/readback semantics while reusing the EEA-3 event and replay model.
- Lost-response, owner-reconciliation, and owner-cancellation retained outcomes can all be represented without Workflow knowing how they were produced.
- No owner-state classifier, automatic retry, higher attempt ordinal, queue, lease, or second coordinator is introduced.

#### Non-goals

- Implement References outcome discovery, journal classification, reconciliation, cancellation, or adapters in Workflow.
- Mint owner effect authority from a preparation or application admission result, interpret credentials in Workflow, or bypass the owner's entry-time state and authority recheck.
- Supersede an already linked ambiguous outcome in the first EEA-4 slice.
- Invoke a synthetic or real owner effect.

### `testing-workflow-owner-outcome-evidence-admission` — Verify Workflow pre-start authorization and owner-evidence admission

Verify the nominal preparation and final start-authorization admission branch, pure owner-evidence validation, and public complete-history-event admission against EEA-3 history, repository outcomes, restart, and replay with independent literal oracles and non-effecting fake hosts and authorization adapters.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Pre-start decision table, pure evidence validation, and exclusions)

#### Inputs

- The Workflow preparation and final start-authorization admission, evidence-validation, and public history-admission implementation and accepted architecture.
- The applicable Workflow owner test and validation policies.

#### Outputs

- Workflow evidence for every closed preparation disposition, final authorization result, and generic-link partition, exact zero-public-start behavior, every outcome kind, exact `HistoryEvent` construction, append/readback partitions, fail-closed substitutions, restart, and replay continuation.

#### Changes

- Test direct `APPENDED` linkage plus newly registered and pristine disposition plus an immediately evaluated, exactly correlated `ADMITTED` result reaches a non-effecting fake `TaskMethodHost.start` exactly once.
- Test existing or duplicate registration, prior start claim, prior entry, prior outcome, indeterminate owner evidence, `NOT_ADMITTED_OR_STALE`, `INDETERMINATE`, missing or failed admission adapter, lost linkage, idempotent linkage, conflict, indeterminate linkage, and restart each produce exactly zero public start calls and the required closed waiting or technical result.
- Prove no branch uses an exception or preflight-only check as normal policy, decodes freshness or permission from an opaque reference, performs owner-outcome discovery, or treats preparation or application admission as owner effect authority.
- Prove exact authorization-result correlation across run, binding, occurrence, attempt, retained intent, and `AuthorizationReference`; reject substituted, stale, reusable, credential-bearing, or mismatched results; prove the owner remains responsible for exact entry-time state and authority recheck and that retained generic history prevents another start after restart.
- Test all five existing owner outcomes against one exact unmatched intent and literal expected history key, expected head, `OutcomeLinked` body, and complete `HistoryEvent` fields.
- Test lost-response, reconciliation-produced, and cancellation-produced retained-record provenance as opaque equivalent inputs.
- Reject alternate plan, binding, run, occurrence, attempt, intent, outcome, kind, owner reference, preparation result, disposition, final authorization result, authorization reference, and already-linked history.
- Prove pure validation performs no repository or owner call, while only the public Workflow operation calls the supplied repository adapter.
- Test direct append, idempotent append, conflict, indeterminate-before-commit, indeterminate-after-commit, exact-head readback, neighboring-event rejection, and stale-head rejection without exposing those semantics to Bootstrap.
- Prove admitted evidence is accepted by existing pure replay and only `SUCCEEDED` can proceed through existing success admission.

#### Acceptance

- Focused and full Workflow validation, formatting, typing, build, isolated install, generated-document, and diff checks pass at exact revisions.
- Independent literal tests prove the complete preparation, final authorization, and generic-link decision table and zero-public-start partitions without copying References classification or application grant semantics.
- No test invokes a real owner operation or protected effect, and the result makes no production, deployment, or effect claim.

#### Non-goals

- Test References SQL, `ProvisionSemantics`, provider behavior, reconciliation, or cancellation.
- Invoke a real owner `start` or another protected operation.

### `implementation-references-canonical-task-source` — Author the canonical References PDF-provision Task source

Admit the then-current exact References revision or artifact and author one canonical compiler-consumable PDF-provision Task source whose exact EFFECTFUL method derives the canonical Task and method-boundary identities.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `reference-pilot-architecture` (Canonical Task-source authoring, current-artifact admission, and source-derived identities)

#### Inputs

- A separately authorized References owner task and clean worktree based on the then-current reviewed References main or exact artifact; PR #42 merge d9bf7d044eb7b9aad3cb1276f3925652d9a21622 is the current review snapshot only.
- The verified Workflow preparation and final start-authorization admission, evidence-validation, and public history-admission artifact.
- The accepted Reference PDF provision architecture and immutable historical owner-fixture evidence at ecfffa59d67b0c3d390bac4faba106ef43390373.

#### Outputs

- One validated canonical PDF-provision Task source and EFFECTFUL method with deterministic source-derived Task and method-boundary identities.

#### Changes

- First admit and revalidate the then-current exact References revision or artifact and record its compatibility inputs.
- Author the exact bounded request, result, error, evidence, CPN fragment, Task path, method name, payload contracts, and EFFECTFUL route required by the owner descriptor and manifest.
- Derive Task and method-boundary identities only from canonical source and method validation; do not copy or accept independent identity literals.
- Keep historical manually declared Task, method, and binding identities immutable and fail closed against the new source-derived identities.

#### Acceptance

- Canonical serialization and repeated validation derive identical exact Task and method-boundary identities.
- Alternate source, method, route kind, fragment, Task path, or payload contract fails before compiler selection.
- No owner host, attempt journal, staged stream, reconciliation, cancellation, provider, or effect is invoked.

#### Non-goals

- Treat ecfffa59d67b0c3d390bac4faba106ef43390373 as current package authority.
- Select an implementation, construct a binding, or alias historical manual identities.
- Execute owner preparation or start.

### `testing-references-canonical-task-source` — Verify the canonical References PDF-provision Task source

Verify current-artifact admission, canonical Task-source validation, deterministic source-derived identities, exact method lookup, and historical manual-identity rejection before compiler selection.

- Value: `verification`
- Estimated size: `medium`
- Requirements bindings: `reference-pilot-architecture` (Canonical source validation and historical fail-closed behavior)

#### Inputs

- The canonical References PDF-provision Task source and exact admitted owner artifact.
- Exact compatible Workflow SDK source-validation contracts.

#### Outputs

- References owner evidence that the canonical source and method are the sole producers of the identities consumed by selection.

#### Changes

- Assert literal canonical source fields, method route, payload roles, CPN fragment, Task path, and derived identities.
- Repeat validation and serialization to prove identity determinism.
- Reject alternate source, method, route kind, fragment, payload contract, stale artifact, and every historical manual identity.
- Assert zero selection, compiler-binding construction, owner preparation, start, journal mutation, or effect calls.

#### Acceptance

- Focused and full applicable References checks pass against the exact admitted current artifact.
- Tests do not use historical manual identities as expected canonical values.
- The exact accepted source artifact and derived identities are recorded for selection.

#### Non-goals

- Test post-compile binding admission or runtime adapters.
- Execute a synthetic PDF.

### `implementation-references-canonical-selection-admission` — Implement References canonical selection and admission

Implement the smallest References-owned path from the verified canonical PDF-provision Task source and exact source-derived method identity to Workflow compiler selection and exact admitted plan-owned binding.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `reference-pilot-architecture` (Canonical compiler selection and admission)

#### Inputs

- The verified canonical References Task source, source-derived Task identity, source-derived EFFECTFUL method-boundary identity, and exact admitted current owner artifact.
- The verified Workflow preparation and final start-authorization admission, evidence-validation, and public history-admission artifact and exact EEA-3 compiler interfaces.
- The accepted Reference PDF provision architecture.

#### Outputs

- References canonical selector, post-compile admission, and pre-effect conformance tests.

#### Changes

- Consume only the canonical Task and EFFECTFUL method-boundary identities derived by the verified source; combine them with the exact descriptor and manifest from the admitted current owner artifact.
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

Verify exact source-to-selection continuity, canonical compiler selection, binding admission, current-artifact compatibility, and immutable historical-identity rejection before nominal owner adapters are implemented.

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

Implement References-owned `InputMaterializer`, the owner side of Workflow's nominal closed preparation/start-eligibility contract, `TaskMethodHost`, `OwnerRecordLoader`, and query-only outcome discovery around unchanged PDF-provision semantics and journal authority.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `reference-pilot-architecture` (Nominal adapter and query-only discovery contracts)

#### Inputs

- The verified canonical References selection and admission artifact.
- The verified Workflow preparation and final start-authorization admission, pure evidence-validation, and public history-admission APIs and EEA-3 nominal ports.
- The unchanged owner semantics revalidated at the exact admitted current References artifact, with the ecfffa59 fixture retained only as historical evidence.

#### Outputs

- References nominal adapters, closed owner preparation dispositions, entry-time recheck, and explicit absent-or-exact outcome discovery suitable for joined pre-effect composition.

#### Changes

- Materialize the exact bounded owner intent-reference payload from application inputs and opaque grants without opening staged bytes.
- Implement the owner side of Workflow's nominal preparation/start-eligibility contract by returning the exact retained intent plus a durable closed disposition derived from the unchanged attempt journal: newly registered and pristine, existing or duplicate, prior start claim, prior entry, prior outcome, or indeterminate evidence.
- Load exact retained intents and outcomes by opaque owner reference from the existing attempt journal.
- For duplicate or existing registration, indeterminate evidence, prior owner activity, stale authorization, or lost or non-new generic linkage, consume Workflow's closed zero-public-start result, run exact outcome discovery first, and stop when unresolved unless a separately authorized owner reconciliation is explicitly invoked outside Workflow.
- At actual `TaskMethodHost.start`, recheck exact owner state and authorization before entry; readiness never mints effect authority.
- Discover an exact retained outcome without calling `prepare`, `start`, `reconcile`, or `cancel_before_entry` and without classifying SQL or backend state.
- Do not encode freshness only in opaque references, use exceptions as policy, or rely on the existing `ReferenceDocumentProvisionHost.start` internal reconciliation branches as EEA-4 recovery; keep `ProvisionSemantics`, stable start behavior, authority checks, attempt journal, explicit reconciliation, cancellation, and provider composition unchanged.

#### Acceptance

- Every adapter is nominal, bound to the exact compiler-emitted binding, and revalidated against the exact admitted current References artifact.
- Absent discovery remains unavailable evidence and is never inferred as an owner outcome.
- No second owner attempt ledger or duplicate classifier is introduced.
- Implementation tests prove duplicate or existing registration, indeterminate evidence, lost generic intent-link acknowledgement, idempotent generic linkage, stale authorization, and prior owner activity all return through Workflow's nominal branch with exactly zero public `TaskMethodHost.start` calls.

#### Non-goals

- Invoke `ProvideReferencePdf.provide` under this implementation slice.
- Move owner adapters into Bootstrap or Workflow.
- Supersede a generic history outcome already linked to the attempt.

### `testing-references-workflow-adapters-pre-effect` — Verify References Workflow adapters before effect

Verify the References materializer, owner implementation of Workflow's closed preparation/start-eligibility contract, host binding, entry-time recheck, retained-record loader, and outcome discovery without calling public owner `start`, reconciliation, cancellation, or the PDF effect.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `reference-pilot-architecture` (Pre-effect adapter validation and zero-start gate)

#### Inputs

- The References nominal, preparation/start-eligibility, and discovery adapters.
- Sanitized retained owner records and isolated disposable attempt stores.
- The applicable Project Koios Python test policy.

#### Outputs

- References pre-effect adapter evidence with independent literal oracles and asserted zero owner-entry calls.

#### Changes

- Test exact materialized payload fields, bounds, containment, and grant correlation.
- Test exact host binding and literal closed preparation dispositions for newly registered and pristine, existing or duplicate, prior start claim, prior entry, prior outcome, and indeterminate owner evidence in an isolated attempt store while instrumenting public `start` as forbidden.
- Test Workflow's zero-public-start result followed by loader and discovery against exact retained intent, cancellation outcome, reconciliation outcome, lost-response outcome, duplicate registration, lost or non-new generic linkage, stale authorization, prior start claim, prior entry, prior outcome, indeterminate or absent evidence, and substituted references using sanitized journal fixtures.
- Assert no freshness is decoded from an opaque reference, no exception selects normal policy, discovery never calls owner operations or runs `ProvisionSemantics` as a second classifier, and actual entry would recheck state and authorization.
- Run required owner layout, focused and full tests, formatting, typing, builds, isolated install, generated-document, and diff checks.

#### Acceptance

- No test calls public `TaskMethodHost.start`, `ReferenceDocumentProvisionHost.start`, `reconcile`, `cancel_before_entry`, or `ProvideReferencePdf.provide`; duplicate, prior-activity, indeterminate, stale-authorization, and lost-generic-history cases assert exactly zero starts.
- The existing owner semantics and attempt-journal tests remain unchanged and passing.
- All payloads and evidence remain synthetic, bounded, and path-free.

#### Non-goals

- Exercise live owner effect outcomes.
- Infer production correctness from adapter fixtures.

### `implementation-bootstrap-eea4-composition` — Implement Bootstrap EEA-4 composition

Implement Bootstrap-owned exact configuration, explicit grants, one concrete final start-authorization-admission adapter and grant lifecycle, one local disposable generic-history adapter, process lifecycle, Workflow and References wiring, and safe status projection.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Bootstrap configuration, grants, local history, lifecycle, and status ownership), `reference-pilot-architecture` (Exact owner wiring and containment)

#### Inputs

- Verified exact Workflow preparation and final start-authorization admission, evidence/history admission, and References artifacts from the preceding serial slices.
- The accepted Bootstrap ownership boundary.
- A separately authorized Bootstrap implementation task.

#### Outputs

- A local bounded Bootstrap composition that is independently testable before owner effect entry.

#### Changes

- Admit exact Workflow, SDK, Mothership, References, and application revisions or artifacts at startup.
- Require explicit operator initiation, application grant, correlation-only attempt authorization reference, and a separately absent-by-default effect-entry grant.
- Implement the concrete final start-authorization-admission adapter over current application and effect grants. Evaluate at invocation time, return only exactly correlated `ADMITTED`, `NOT_ADMITTED_OR_STALE`, or `INDETERMINATE`, expose no credential, mint no owner authority, and treat the result as non-reusable.
- Implement one local single-caller `RunHistoryRepository` adapter that faithfully provides bounded load and compare-and-append status results, explicit artifact location, and deterministic cleanup; create no repository-tracked or service-wide runtime database and place no event construction, conflict policy, indeterminate resolution, or exact-readback orchestration in Bootstrap.
- Wire only public or explicitly accepted Workflow preparation and final start-authorization admission, evidence/history admission, and References boundaries and keep owner private SQL, storage, observer, and classifier code outside Bootstrap.
- Project exact technical and owner status identities without raw paths, PDF bytes, credentials, capabilities, private requests, or owner evidence bodies.
- Fail closed on dirty or incompatible source evidence, missing grants, malformed payloads, substituted records, unavailable adapters, and shutdown errors.

#### Acceptance

- Bootstrap starts and stops the pre-effect composition deterministically and removes disposable local state.
- No Bootstrap code implements scheduling, occurrence or attempt derivation, Workflow authorization-result correlation semantics, owner authority, outcome classification, retry, reconciliation, owner cancellation policy, owner journal storage, `HistoryEvent` construction, or generic-history append/readback interpretation.
- The effect-entry grant is absent; final authorization admission returns `NOT_ADMITTED_OR_STALE` and the closed pre-start branch returns before public owner `start` in default and pre-effect test configurations.

#### Non-goals

- Create a daemon, queue, worker fleet, persistent runtime database, or second workflow service.
- Wire browser or Pi actions directly to owner effects.
- Execute a synthetic or real PDF effect.

### `testing-bootstrap-eea4-composition-pre-effect` — Verify Bootstrap EEA-4 composition before effect

Verify configuration, current-grant final start-authorization admission, local history, lifecycle, containment, wiring, and status projection with fake or forbidden-start owner boundaries.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Bootstrap pre-effect acceptance)

#### Inputs

- The Bootstrap composition implementation.
- Exact compatible Workflow and References artifacts and sanitized fixtures.

#### Outputs

- Bootstrap pre-effect unit, application, lifecycle, and containment evidence.

#### Changes

- Test exact artifact admission and all revision, binding, plan, payload, grant, final authorization-result correlation, history, owner-reference, and retained-record substitution failures.
- Test the concrete authorization adapter's `ADMITTED`, `NOT_ADMITTED_OR_STALE`, and `INDETERMINATE` partitions at invocation time, exact run/binding/occurrence/attempt/retained-intent/reference correlation, absent/revoked/expired grants, unavailable checks, non-reusability, and credential exclusion.
- Test repository adapter status fidelity, bounded load, restart from disposable history, shutdown, cleanup, and absence of repository-tracked state; exercise conflict, indeterminate, and exact-readback policy only through the public Workflow operation.
- Test safe status envelopes with independent expected JSON and no sensitive or owner-private fields.
- Instrument every owner start, reconciliation, cancellation, provider, and staged-stream boundary as forbidden.

#### Acceptance

- Applicable Bootstrap Python, TypeScript, schema, generated-document, lifecycle, and staged-snapshot checks pass.
- No test requires private data, network, ambient session state, or an owner effect.
- No duplicate owner journal, owner authority, Workflow correlation implementation, scheduler, retry policy, or classifier is present.

#### Non-goals

- Use browser success as proof of Workflow or References semantics.
- Call owner `start` or prepare the one-effect authorization request before joined conformance.

### `testing-joined-eea4-pre-effect-conformance` — Verify joined EEA-4 pre-effect conformance

Verify the exact canonical compiler-to-Workflow-to-References-to-Bootstrap path through closed preparation and final start-authorization admission, discovery-first zero-start handling, evidence admission, replay, and status projection while proving zero public owner `start` calls.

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

- Revalidate the exact current References artifact, validate the canonical PDF-provision Task source and source-derived identities, compile it, and admit the exact plan-owned binding.
- Run the extended Workflow path through occurrence selection, materialization, attempt derivation, exact owner preparation, every closed owner start disposition, every final authorization-admission family and correlation partition, and every generic intent-link result in isolated disposable stores.
- For every duplicate, prior-activity, indeterminate owner evidence, `NOT_ADMITTED_OR_STALE`, `INDETERMINATE`, authorization-correlation substitution, lost-link, idempotent-link, and restart partition, assert the closed Workflow result, exactly zero public starts, and exact query-only discovery before any separately authorized reconciliation; then use sanitized already-retained non-effect outcomes to exercise pure Workflow evidence validation, the public Workflow complete-event append/readback operation over Bootstrap's adapter, replay, pause, and safe status projection.
- Exercise every task, method, selection, binding, plan, transition, descriptor, manifest, occurrence, attempt, intent, outcome, owner reference, revision, request, staged-target, and source substitution through public boundaries.
- Capture exact artifacts, commands, fixtures, owner and generic journal evidence, zero-start instrumentation, cleanup, and clean-worktree status.

#### Acceptance

- The source-derived canonical plan member reaches the real References preparation boundary unchanged; every owner disposition and final authorization result is exact and nominal; the exact intent is linked only through Workflow-owned history semantics; and no freshness or permission policy depends on opaque-reference contents, exceptions, or preflight-only checks.
- The retained non-effect outcome is admitted and replayed without owner operation invocation.
- Every substitution fails closed; duplicate or existing owner registration, prior owner activity, indeterminate owner evidence, not-admitted-or-stale or indeterminate final authorization, authorization-result mismatch, lost or non-new generic intent linkage, and restart each use the closed Workflow branch, discovery first, and exactly zero public owner `start` calls.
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

- Review stale owner-artifact use, manual identity injection, aliasing, private imports, capability and path leakage, duplicate storage, confused deputy, retry, closed preparation disposition integrity, final authorization-result correlation and invocation-time evaluation, admission-result reuse, entry-time recheck, exception-as-policy, opaque-reference freshness or permission, lost generic history, outcome inference, response loss, cancellation, shutdown, and cleanup risks.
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
- Joined pre-effect conformance proving canonical preparation, every closed owner disposition, final authorization result, and generic-link partition, exact linkage, discovery-first zero-start behavior, substitution rejection, replay, cleanup, and zero owner starts.
- The exact fixture bytes, SHA-256, byte count, collection and citekey target, grants, worktrees, commands, expected receipt and binding changes, cleanup, stop conditions, and recovery limits.

#### Outputs

- Only on an explicit affirmative decision: one unexpired operator authorization for exactly one named local synthetic owner start under the exact request package.

#### Changes

- State that authorization is prospective, bounded to the named artifacts and command, and cannot be inferred from technical review.
- State whether query-only outcome discovery and, if needed, one explicitly bounded owner reconciliation query are included as recovery operations; neither permits another owner start.
- Exclude cancellation after start claim, automatic retry, a second attempt, another fixture, network access, release, deployment, and publication.

#### Acceptance

- No effect begins before an explicit affirmative operator decision.
- The authorization is invalidated by any revision, artifact, fixture, target, grant, command, or worktree change.
- Declining or deferring the request emits no authorization output, cannot satisfy any execution dependency, and leaves execution blocked while preserving the reviewed pre-effect software evidence without an effect claim.

#### Non-goals

- Emit an authorization output for a declined, deferred, expired, changed, or ambiguous decision.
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

- Cross `TaskMethodHost.start` at most once and only when Workflow's exact nominal preparation/start-eligibility result is newly registered and pristine, the generic `IntentLinked` append is directly new, the immediately evaluated and exactly correlated final start-authorization result is `ADMITTED`, and the owner recheck at actual entry confirms no prior start claim, entry, outcome, or missing owner authority; never call it again after possible entry, timeout, response loss, process interruption, or ambiguous technical state.
- For duplicate or existing registration, prior owner activity, indeterminate owner evidence, `NOT_ADMITTED_OR_STALE` or `INDETERMINATE` final authorization, authorization-result mismatch, or lost, idempotent, conflict, or indeterminate generic linkage, the closed Workflow branch must call no public `start`; use exact discovery first and only the specifically authorized optional bounded reconciliation query when unresolved. If a direct start response is lost, use the same discovery-first recovery, then admit exact retained evidence through the public Workflow history operation.
- Replay retained evidence without owner invocation and project safe status.
- Stop immediately on incompatible artifacts, substituted inputs, missing grants, unexpected target mutation, unavailable evidence, cleanup failure, or any condition outside the authorization.

#### Acceptance

- The public owner `start` call count is exactly one only when the nominal owner disposition is newly registered and pristine, the generic link is direct-new, final authorization admission is exactly correlated and `ADMITTED`, and entry-time owner recheck passes; otherwise zero, never greater than one.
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
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-workflow-owner-outcome-evidence-admission` | Adds nominal closed preparation and final start-authorization admission, the pre-start branch, pure owner-evidence validation, and public Workflow-owned complete-event append/readback operation. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-workflow-owner-outcome-evidence-admission` | Verifies the complete preparation, final authorization, and generic-link decision table, zero-public-start partitions, pure validation, and generic-history append/readback behavior before downstream owner work consumes it. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-references-canonical-task-source` | Admits the current owner artifact and authors the canonical source that derives Task and method identities. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-references-canonical-task-source` | Verifies source-derived identities and historical manual-identity rejection before selection. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-references-canonical-selection-admission` | Connects verified source-derived References identities to exact compiler-owned plan evidence. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-references-canonical-selection-admission` | Verifies compiler and plan admission before runtime adapters. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-references-workflow-adapters` | Provides the owner-owned nominal materializer, closed preparation disposition, host, loader, entry-time recheck, and discovery adapters. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-references-workflow-adapters-pre-effect` | Verifies owner adapters with an explicit zero-start gate. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-bootstrap-eea4-composition` | Adds application configuration, grants, the concrete final authorization-admission adapter, local history, lifecycle, wiring, and safe projection. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-bootstrap-eea4-composition-pre-effect` | Verifies Bootstrap composition without owner entry. |
| `deliver-bootstrap-workflow-eea4-adoption` | `testing-joined-eea4-pre-effect-conformance` | Proves the exact joined path through closed preparation and final authorization admission, linkage, discovery-first zero-start handling, evidence admission, and replay. |
| `deliver-bootstrap-workflow-eea4-adoption` | `review-eea4-pre-effect-evidence` | Reviews all pre-effect evidence and prepares the prospective protected-operation request. |
| `deliver-bootstrap-workflow-eea4-adoption` | `review-authorize-one-local-synthetic-pdf-effect` | Separates operator authorization from technical review. |
| `deliver-bootstrap-workflow-eea4-adoption` | `implementation-execute-one-local-synthetic-pdf-effect` | Executes at most one exact authorized local owner start. |
| `deliver-bootstrap-workflow-eea4-adoption` | `review-one-effect-evidence-and-close-eea4` | Closes the bounded EEA-4 evidence without production-adoption claims. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `architecture-reconcile-exact-eea4-boundary` | Current parent and Reference PDF provision architecture documents plus this serial EEA-4 task decomposition. | `review-cross-owner-eea4-architecture` | The reconciled parent, pilot, and task architecture outputs. | Owner review requires the exact current architecture rather than predecessor assumptions. |
| `review-cross-owner-eea4-architecture` | A no-blocking-findings cross-owner architecture review with technical review kept separate from mutation and effect authorization. | `implementation-workflow-owner-outcome-evidence-admission` | The accepted cross-owner EEA-4 architecture. | Workflow implements the smallest missing public seam first. |
| `implementation-workflow-owner-outcome-evidence-admission` | Stable or explicitly experimental Workflow APIs for nominal closed preparation and final start-authorization admission, pure exact owner-outcome validation, and public complete-history-event admission plus non-effecting fake-host and authorization-adapter tests. | `testing-workflow-owner-outcome-evidence-admission` | The Workflow preparation and final start-authorization admission, evidence-validation, and public history-admission implementation and accepted architecture. | Downstream owners must consume a verified exact Workflow boundary. |
| `testing-workflow-owner-outcome-evidence-admission` | Workflow evidence for every closed preparation disposition, final authorization result, and generic-link partition, exact zero-public-start behavior, every outcome kind, exact `HistoryEvent` construction, append/readback partitions, fail-closed substitutions, restart, and replay continuation. | `implementation-references-canonical-task-source` | The verified Workflow preparation and final start-authorization admission, evidence-validation, and public history-admission artifact. | References authors its canonical Task source against the exact verified Workflow artifact chain. |
| `implementation-references-canonical-task-source` | One validated canonical PDF-provision Task source and EFFECTFUL method with deterministic source-derived Task and method-boundary identities. | `testing-references-canonical-task-source` | The canonical References PDF-provision Task source and exact admitted owner artifact. | Selection cannot consume identities until owner-local source validation passes. |
| `testing-references-canonical-task-source` | References owner evidence that the canonical source and method are the sole producers of the identities consumed by selection. | `implementation-references-canonical-selection-admission` | The verified canonical References Task source, source-derived Task identity, source-derived EFFECTFUL method-boundary identity, and exact admitted current owner artifact. | References selection must consume verified source-derived identities rather than historical manual literals. |
| `implementation-references-canonical-selection-admission` | References canonical selector, post-compile admission, and pre-effect conformance tests. | `testing-references-canonical-selection-admission` | The References selector and admission implementation. | Canonical compiler admission must pass before runtime adapters are written. |
| `testing-references-canonical-selection-admission` | References pre-effect compiler and plan-admission evidence. | `implementation-references-workflow-adapters` | The verified canonical References selection and admission artifact. | Nominal adapters must bind only to the verified plan-owned compiler output. |
| `implementation-references-workflow-adapters` | References nominal adapters, closed owner preparation dispositions, entry-time recheck, and explicit absent-or-exact outcome discovery suitable for joined pre-effect composition. | `testing-references-workflow-adapters-pre-effect` | The References nominal, preparation/start-eligibility, and discovery adapters. | References adapters require owner-local zero-start verification before Bootstrap wiring. |
| `testing-references-workflow-adapters-pre-effect` | References pre-effect adapter evidence with independent literal oracles and asserted zero owner-entry calls. | `implementation-bootstrap-eea4-composition` | Verified exact Workflow preparation and final start-authorization admission, evidence/history admission, and References artifacts from the preceding serial slices. | Bootstrap composes only reviewed public owner artifacts. |
| `implementation-bootstrap-eea4-composition` | A local bounded Bootstrap composition that is independently testable before owner effect entry. | `testing-bootstrap-eea4-composition-pre-effect` | The Bootstrap composition implementation. | Bootstrap must pass owner-free lifecycle and containment checks before joined conformance. |
| `testing-bootstrap-eea4-composition-pre-effect` | Bootstrap pre-effect unit, application, lifecycle, and containment evidence. | `testing-joined-eea4-pre-effect-conformance` | The serially verified Workflow, References, and Bootstrap artifacts. | Joined conformance begins only after every owner-specific pre-effect slice passes. |
| `testing-joined-eea4-pre-effect-conformance` | Joined pre-effect conformance evidence ready for an independent protected-effect authorization review. | `review-eea4-pre-effect-evidence` | Workflow, References, Bootstrap, and joined pre-effect diffs and validation evidence. | The effect request must be based on complete zero-start evidence. |
| `review-eea4-pre-effect-evidence` | A no-blocking-findings pre-effect review and one exact prospective effect request package. | `review-authorize-one-local-synthetic-pdf-effect` | The no-blocking-findings cross-owner architecture and pre-effect implementation reviews. | The operator receives one exact request only after technical findings are resolved. |
| `review-authorize-one-local-synthetic-pdf-effect` | Only on an explicit affirmative decision: one unexpired operator authorization for exactly one named local synthetic owner start under the exact request package. | `implementation-execute-one-local-synthetic-pdf-effect` | The explicit unexpired operator authorization for the exact named effect. | Protected owner entry cannot be inferred from architecture, implementation, tests, or review. |
| `implementation-execute-one-local-synthetic-pdf-effect` | One bounded local execution record containing exact Workflow generic history, References owner evidence, safe Bootstrap status, cleanup, and final worktree state. | `review-one-effect-evidence-and-close-eea4` | The authorized execution record or the documented pre-entry stop record. | The bounded EEA-4 conclusion follows independent review of the exact authorized execution evidence. |
