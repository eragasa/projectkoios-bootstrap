<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json. -->

# Reference PDF provision — Workflow host composition

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.workflow.reference-pdf-provision`
- Architecture version: `0.2.1`
- Status: **Draft**
- Source SHA-256: `367d888c1a313501e320d8e92a16119ec691400990b72169b752942bc640e631`

## Parent relationship

The [Workflow integration parent](../index.md) owns the shared Bootstrap, Workflow, and operation-owner boundaries. This document defines the exact EEA-4 composition for the first References PDF-provision pilot and narrows all delivery before effect entry to serial pre-effect slices.

## Pilot identity and evidence

| Evidence | Exact identity | Established scope |
| --- | --- | --- |
| Current References package baseline | PR #42 merge `d9bf7d044eb7b9aad3cb1276f3925652d9a21622`, tree `044998889e0ec428efbe4f8eef194bf8bf92baa2` | Current merged References `main` package authority at review time. Future implementation must admit and revalidate the then-current exact revision or artifact before authoring or selecting the owner operation. |
| Historical References owner fixture | Merge `ecfffa59d67b0c3d390bac4faba106ef43390373`, tree `8c71adce85d772797330fd81bfd466c90dc9ceae`, task `projectkoios.tasks.references.workflows.documents.pdf.provision#implement-effectful-owner-fixture` | Immutable historical evidence for durable synthetic PDF-provision owner behavior, `ProvisionSemantics`, stable start key, attempt journal, query-only reconciliation, and pre-entry cancellation, using manually declared compiled-plan-like identities. |
| Workflow EEA-3 | Merge `55071544bbecc698d6284ef8259993fea39d6957`, tree `ba34fb6abb514f63659c8300481788b24be878eb` | Effectful-only plan admission, deterministic runtime identities, generic history, nominal owner ports, possible-entry fencing, exact returned-outcome linkage, restart, and pure replay over a non-effecting host. |
| Predecessor compiler/runtime acceptance | Merge `d89fb49da4f670e2c8b5d6d25a00d9bafa881ac8`, tree `1add31bc6ff5f7c4fcf28f3b5c69d85a904008d3` | Compiler-emitted binding continuity through earlier lifecycle APIs without owner execution. It remains distinct predecessor evidence. |

These evidence sets do not yet prove joined EEA-4 conformance. The historical fixture is not current package authority, does not author a canonical compiler-consumable PDF-provision Task source, and does not implement Workflow EEA-3's nominal `InputMaterializer`, `TaskMethodHost`, or `OwnerRecordLoader`. EEA-3 also has no public external evidence-admission operation after an exact intent link survives a lost owner response.

## Selected owner operation

- Operation: `projectkoios.references.document.reference.intake.provide-pdf@1`.
- Implementation revision: `projectkoios.references.workflows.documents.pdf.provision.sqlite-sha256@1`.
- Domain action: `projectkoios.references.document.reference.intake.action.ProvideReferencePdf.provide(request=..., stream=...)`.
- Existing References owner boundary: `ReferenceDocumentProvisionHost.prepare`, `start`, `reconcile`, and `cancel_before_entry` plus `ReferenceDocumentProvisionAttemptStore` and `ProvisionSemantics`.
- EEA-4 Workflow-facing boundary: References-owned nominal adapters over the exact compiler binding and existing owner fixture. Bootstrap never dispatches directly to `ProvideReferencePdf.provide`, substitutes `ReceivePdf`, or splits receipt and binding into separate Workflow effects.

The owner action receives the PDF before explicitly binding the selected collection and citekey. When explicit binding reports a conflict after durable receipt, the result remains the typed `RECEIVED_UNBOUND` partial-effect state and maps through unchanged `ProvisionSemantics` to `FAILED_AFTER_APPLY`. An absent binding alone does not establish that outcome.

## Canonical Task-source authoring and validation

Before selection, References must author and validate one canonical compiler-consumable PDF-provision `Task` source and one canonical EFFECTFUL method at the then-current exact References revision or artifact. The Task source and method boundary derive the canonical `task_identity` and `method_boundary_identity`; neither identity may be copied from the historical manual fixture or supplied as an independent literal.

- The source declares the exact bounded request, result, error, evidence, CPN fragment, Task path, method name, and EFFECTFUL route needed by the selected owner descriptor and manifest.
- Owner-local validation proves canonical serialization, deterministic source-derived identities, exact method lookup, payload-role compatibility, and rejection of alternate source, method, route kind, CPN fragment, or payload contract.
- The implementation task must first admit and revalidate the then-current exact References revision or artifact. PR #42 merge `d9bf7d0` is the current review snapshot, not a perpetual implementation pin.
- Historical manually declared task, method, and binding identities at `ecfffa59` remain immutable provenance and must fail closed against the canonical source-derived identities.

## Canonical compiler selection and admission

Only after canonical Task-source validation may References select and admit the owner implementation. The selector consumes the exact identities derived from that validated source and method; it does not mint, copy, alias, or rewrite them.

- The selector combines the source-derived canonical `task_identity` and EFFECTFUL `method_boundary_identity` with the exact owner descriptor and manifest required by `WorkflowEffectfulTaskMethodImplementationSelection`.
- `WorkflowCompiler` remains the only producer of `WorkflowEffectfulTaskMethodImplementationBinding` and the enclosing `WorkflowExecutionPlanClosure`.
- Post-compile admission requires exact source-to-selection and selection-to-binding equality, derived binding content identity, task path, transition name, contract version, and object-identity membership in the admitted root plan's effectful binding tuple.
- Admission rejects substituted current artifact, Task source, method boundary, descriptor, manifest, implementation revision, source-bundle digest, plan, task path, transition, contract version, request role, staged target, and source observation.
- The authoring, selector, and admission layers create no receipt, binding, storage, observation, outcome, reconciliation, cancellation, or provider semantics and add no identity alias for the historical fixture.

## References-owned Workflow adapters

| Adapter | Required behavior | Forbidden behavior |
| --- | --- | --- |
| `InputMaterializer` | Materialize the one exact bounded owner intent-reference payload from the admitted application request, opaque staged-document observation handle, exact capability identities, and explicit authorization reference; return payloads matching the compiler descriptor exactly. | No owner preparation or entry, no staged stream open, no authority minting, no occurrence or attempt creation, and no path, PDF byte, credential, or live capability in the payload. |
| `TaskMethodHost` | Expose the exact admitted compiler binding and owner loader; adapt Workflow `prepare` to the existing References intent registration and return durable evidence of whether this exact registration was newly created; permit Workflow `start` only when that new-registration evidence and the directly new generic intent-link fence are both present and the journal proves no prior start claim, entry, or outcome. | No rewritten binding or intent, no automatic retry, no direct call to `ProvideReferencePdf.provide`, no use of the existing host's internal reconciliation branches as EEA-4 recovery, no start after duplicate registration or lost/non-new generic linkage, and no synthetic effect during pre-effect verification. |
| `OwnerRecordLoader` | Load exact retained intent and outcome records by opaque owner reference from the existing attempt journal and reconstruct the exact Workflow `RetainedIntent` or `RetainedOutcome`. | No owner invocation, state observation, reconciliation, cancellation, repair, mutation, classification, or fallback to a different attempt. |
| Outcome discovery | Query the unchanged attempt journal for the exact attempt named by the retained intent and return an explicit absent or exact retained-outcome result and opaque reference. It supports evidence retained after lost response, owner-controlled reconciliation, or owner-controlled pre-entry cancellation. | No call to `prepare`, `start`, `reconcile`, or `cancel_before_entry`; no SQL-state classification outside `ProvisionSemantics`; no inferred `KNOWN_NOT_APPLIED`; and no outcome fabrication from missing data. |

The adapters may add query indexes, reference encodings, durable prepare-registration evidence, and nominal wrappers only when they preserve the existing journal as the sole owner evidence authority. They may not rewrite historical rows or create a second attempt ledger. Duplicate registration must not cross `TaskMethodHost.start`; the application performs exact outcome discovery first and, only when still unresolved and separately authorized, invokes owner reconciliation. EEA-4 does not rely on the existing `ReferenceDocumentProvisionHost.start` branches that internally call `reconcile`. Owner reconciliation and cancellation remain explicit References application operations, and their retained outcomes become discoverable only after those operations complete.

## EEA-4 composition sequence

1. Bootstrap resolves one reviewed workspace, exact Workflow and References revisions or artifacts, the configured operation, explicit operator initiation, explicit application and attempt grants, and one opaque staged-document observation handle.
2. References admits the then-current exact owner revision or artifact, authors and validates the canonical PDF-provision Task source and method, and derives the canonical Task and method-boundary identities.
3. References selection consumes those source-derived identities. `WorkflowCompiler` emits the binding and closure, and References post-compile admission retrieves the exact plan-owned binding.
4. Bootstrap constructs `WorkflowEffectfulPlan`, configures one local disposable `RunHistoryRepository` adapter, one References `InputMaterializer`, and one References `TaskMethodHost` for the exact binding, then supplies the run identity and opaque authorization reference to `WorkflowEffectfulEngine` and later public Workflow operations.
5. Workflow EEA-3 reconstructs the marking, selects the transition, derives and retains the occurrence identity, asks the materializer for bounded inputs, derives request commitment and attempt identity, and constructs the exact SDK intent.
6. The References host adapter maps Workflow `prepare` to owner intent registration and returns the exact retained intent plus durable new-registration evidence. Workflow appends the intent link through its own history operation. Owner `start` is eligible only when the generic link acknowledgement is directly `APPENDED`, owner registration is newly created, and exact journal readback proves no prior start claim, entry, or outcome.
7. A duplicate owner registration, idempotent or indeterminate generic intent link, lost generic history acknowledgement, or any prior owner start, entry, or outcome produces zero starts. References query-only discovery runs first. If evidence remains unavailable, execution stops; only separately authorized owner reconciliation may query and retain an outcome.
8. When all fences and a separate effect authorization are present, Workflow calls the References `TaskMethodHost.start` once. EEA-4 does not rely on the underlying host's internal start-to-reconcile branches; the adapter must reject or stop before that path could substitute for the explicit recovery sequence.
9. If the direct response is lost, or if References later performs explicit query-only reconciliation or pre-entry cancellation through its own application boundary, References outcome discovery returns the exact already-retained outcome without invoking any owner operation.
10. Workflow's pure EEA-4 validator checks the discovered retained outcome against the admitted plan, unmatched intent, occurrence, attempt, binding, and owner references. A public Workflow-owned operation then constructs the full `HistoryEvent`, derives the exact history key and expected head, calls Bootstrap's configured repository adapter, and owns compare-and-append, conflict, indeterminate, and exact-readback resolution.
11. Normal Workflow replay loads the exact owner records, pauses unchanged for non-success, or re-admits and commits `SUCCEEDED` through deterministic CPN refiring. No owner operation is invoked during replay.
12. Bootstrap projects bounded status from exact Workflow technical results and selected owner outcome metadata without inferring owner success, repairing state, or storing a duplicate attempt journal.

## Owner-outcome discovery and linkage rules

- Discovery is permitted for an exact owner registration correlated to the attempt, including duplicate registration or a lost/non-new generic intent-link acknowledgement. Discovery itself never grants `start`; admission into generic history still requires a verified unmatched `IntentLinked` record.
- An absent discovery result means evidence is unavailable. It does not mean the effect did not occur and cannot be converted to `KNOWN_NOT_APPLIED`, cancellation, timeout, or another owner outcome.
- A discovered outcome must already exist in the References attempt journal and must pass the unchanged `ProvisionSemantics` and Workflow outcome-correlation contracts. The discovery adapter does not rerun the classifier.
- The first EEA-4 slice links at most one owner outcome to the unmatched intent because EEA-3 generic history admits one outcome link per attempt. It does not supersede an already linked `AMBIGUOUS` outcome in generic history or authorize another attempt.
- A reconciliation result that supersedes prior owner ambiguity may be linked only when generic history still has no outcome link and the retained References outcome cites the required prior ambiguous owner outcome. Owner journal history remains complete even though generic history links only the selected exact outcome.
- Cancellation may be linked only when the owner has retained its exact `REJECTED_BEFORE_EFFECT` result before start claim and effect entry. Bootstrap never decides whether cancellation is allowed.

## References-owned invariants

- PDF header, SHA-256, byte-size, staged-source, and capability checks; collection membership; one-to-one citekey binding; collection and citekey provenance; and the complete private owner request.
- Start-key derivation, request-digest collision behavior, atomic start claim, effect-entry evidence, authority admission, and constructor-bound SQLite and SHA-256 storage adapters.
- The closed `ProvisionSemantics` matrix used in live execution and replay, including ordinary pre-entry observation, known non-application, conclusive partial application, ambiguity, prior-ambiguity linkage, and exact retained replay.
- `BOUND` and `ALREADY_BOUND` map to `SUCCEEDED`; `RECEIVED_UNBOUND` or conclusive partial application maps to `FAILED_AFTER_APPLY`; uncertain attribution remains `AMBIGUOUS`.
- Observation and reconciliation are query-only with respect to the owner effect. They do not invoke, repair, roll back, bind, redispatch, or mutate PDF custody, receipt, or binding state. Reconciliation may append immutable owner observation and outcome evidence.
- Cancellation is accepted only before start claim and owner entry and does not claim that owner authority has been checked.

## Bootstrap-owned composition

- Admit exact compatible Workflow, SDK, Mothership, References, and application configuration for one local pilot workspace.
- Require explicit operator initiation, one scoped application grant, one exact Workflow attempt-authorization reference, and a separately prospective effect-entry grant. UI interaction alone grants nothing.
- Own one local disposable generic-history adapter and its cleanup. It is not repository-tracked state, a service-wide database, a queue, a scheduler, or a substitute for the References attempt journal.
- Wire the exact Workflow plan, engine, evidence-admission seam, References selector, materializer, host, loader, and discovery adapters; own startup, shutdown, cancellation of the Bootstrap application operation, and fail-closed dependency checks.
- Project path-free bounded status containing exact run, occurrence, attempt, technical-result, outcome-kind, and opaque evidence identities while excluding raw owner evidence, paths, PDF bytes, credentials, capabilities, and private requests.
- Fail closed when a revision, artifact, owner grant, selection, binding, plan member, payload, history prefix, owner reference, or retained record is absent, substituted, stale, or inconsistent.

Bootstrap does not implement PDF intake, collection binding, owner attempt classification, SQL observation, automatic retry, repair, rollback, owner cancellation policy, effect-grant minting, or a generic Workflow worker.

## Serial pre-effect slices and one-effect gate

1. Workflow pure evidence validation plus the public Workflow-owned complete-event append and readback operation, with owner-free tests.
2. References admission of the then-current exact revision or artifact, canonical PDF-provision Task-source authoring and validation, and source-derived identity tests.
3. References canonical selection from those source-derived identities and post-compile admission with no owner host invocation.
4. References nominal materializer, host, loader, durable new-registration evidence, and query-only discovery adapters with pre-effect tests that never call `start`, `reconcile`, `cancel_before_entry`, or `ProvideReferencePdf.provide`, including duplicate-registration and lost-generic-history zero-start cases.
5. Bootstrap configuration, grants, local generic-history adapter, lifecycle, wiring, and safe projection with fake ports only.
6. Joined pre-effect conformance through canonical compile, plan admission, EEA-3 identity derivation, real References materialization and `prepare`, exact intent linkage, retained non-effect evidence admission, replay, substitution rejection, cleanup, and an asserted zero owner `start` count.
7. Independent pre-effect review and only then a separate prospective operator request for exactly one local synthetic `%PDF-` effect. The request must identify exact fixture bytes and digest, expected receipt and binding mutations, command, cleanup, stop conditions, and response-loss limit.
8. If and only if authorized, one later execution may cross `TaskMethodHost.start` once. Tests and review after that execution reuse retained evidence and replay; they may not obtain additional effects under the same authorization.

## Payload, authority, and limits

- Workflow and Bootstrap records use opaque identities and bounded selected metadata. They contain no source URL, raw path, PDF bytes, credentials, provider data, owner capability, or complete private References request.
- The retained fixture limits remain request 16 KiB, intent reference 4 KiB, receipt 8 KiB, partial-effect error 8 KiB, and attempt evidence 16 KiB unless References separately reviews a compatible evolution.
- A CPN marking, UI approval, type match, digest match, successful compile, available staged object, authorization reference, or new attempt identity is not a References authorization or effect-entry grant.
- `SUCCEEDED`, `FAILED_AFTER_APPLY`, and `AMBIGUOUS` block automatic replacement dispatch. `REJECTED_BEFORE_EFFECT` and `KNOWN_NOT_APPLIED` do not block the generic predicate, but none of the five outcomes authorizes another attempt. The first pilot creates no attempt ordinal above zero.
- The local pilot is single-caller and makes no global exactly-once, queue, lease, failover, worker ownership, production recovery, or arbitrary-document claim.

## Nonclaims and execution gate

- This architecture authorizes no Workflow or References mutation, Bootstrap runtime implementation, dependency update, owner `start`, reconciliation call, cancellation call, synthetic or real effect, provider access, release, deployment, publication, catalog promotion, or owner cutover.
- Pre-effect software evidence is not effect authorization. The later one-effect request is prospective and must be approved before any synthetic `%PDF-` bytes cross the owner entry boundary.
- The pilot does not establish arbitrary asset support, generic document provisioning, automatic ingestion readiness, production-safe workers, post-link ambiguity supersession, higher attempt ordinals, or a durable generic effect service.

## Evidence mapping

- Workflow EEA-3 source: `src/python/projectkoios/workflow/execution/effectful/` and `tests/projectkoios/workflow/execution/effectful/test__effectful_execution_eea3.py` at merge `55071544bbecc698d6284ef8259993fea39d6957`.
- Current References package snapshot at review time: PR #42 merge `d9bf7d044eb7b9aad3cb1276f3925652d9a21622`, tree `044998889e0ec428efbe4f8eef194bf8bf92baa2`; implementation must revalidate the then-current exact revision or artifact.
- Historical References owner-fixture source: `experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/` at merge `ecfffa59d67b0c3d390bac4faba106ef43390373`.
- Bootstrap predecessor compiler/runtime route: `specs/json/tasks/projectkoios/bootstrap/routing/workflow/effectful/compiler/runtime/owner/acceptance.json`.
- Bootstrap predecessor owner-fixture route: `specs/json/tasks/workflow-references-consumption-routing.json`.
- Bootstrap predecessor fake contract: `specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json`.
