<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json. -->

# Reference PDF provision — Workflow host composition

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.workflow.reference-pdf-provision`
- Architecture version: `0.2.0`
- Status: **Draft**
- Source SHA-256: `9558a5fb59705fd188bc785b1534081297e84a1d72c09cabe5af83e68d65d921`

## Parent relationship

The [Workflow integration parent](../index.md) owns the shared Bootstrap, Workflow, and operation-owner boundaries. This document defines the exact EEA-4 composition for the first References PDF-provision pilot and narrows all delivery before effect entry to serial pre-effect slices.

## Pilot identity and evidence

| Evidence | Exact identity | Established scope |
| --- | --- | --- |
| References owner fixture | Merge `ecfffa59d67b0c3d390bac4faba106ef43390373`, tree `8c71adce85d772797330fd81bfd466c90dc9ceae`, task `projectkoios.tasks.references.workflows.documents.pdf.provision#implement-effectful-owner-fixture` | Durable synthetic PDF-provision owner behavior, unchanged `ProvisionSemantics`, stable start key, attempt journal, query-only reconciliation, and pre-entry cancellation, using manually declared compiled-plan-like identities. |
| Workflow EEA-3 | Merge `55071544bbecc698d6284ef8259993fea39d6957`, tree `ba34fb6abb514f63659c8300481788b24be878eb` | Effectful-only plan admission, deterministic runtime identities, generic history, nominal owner ports, possible-entry fencing, exact returned-outcome linkage, restart, and pure replay over a non-effecting host. |
| Predecessor compiler/runtime acceptance | Merge `d89fb49da4f670e2c8b5d6d25a00d9bafa881ac8`, tree `1add31bc6ff5f7c4fcf28f3b5c69d85a904008d3` | Compiler-emitted binding continuity through earlier lifecycle APIs without owner execution. It remains distinct predecessor evidence. |

These evidence sets do not yet prove joined EEA-4 conformance. The References fixture does not implement Workflow EEA-3's nominal `InputMaterializer`, `TaskMethodHost`, or `OwnerRecordLoader`, and EEA-3 has no outcome-discovery or external evidence-admission path after an exact intent link survives a lost owner response.

## Selected owner operation

- Operation: `projectkoios.references.document.reference.intake.provide-pdf@1`.
- Implementation revision: `projectkoios.references.workflows.documents.pdf.provision.sqlite-sha256@1`.
- Domain action: `projectkoios.references.document.reference.intake.action.ProvideReferencePdf.provide(request=..., stream=...)`.
- Existing References owner boundary: `ReferenceDocumentProvisionHost.prepare`, `start`, `reconcile`, and `cancel_before_entry` plus `ReferenceDocumentProvisionAttemptStore` and `ProvisionSemantics`.
- EEA-4 Workflow-facing boundary: References-owned nominal adapters over the exact compiler binding and existing owner fixture. Bootstrap never dispatches directly to `ProvideReferencePdf.provide`, substitutes `ReceivePdf`, or splits receipt and binding into separate Workflow effects.

The owner action receives the PDF before explicitly binding the selected collection and citekey. When explicit binding reports a conflict after durable receipt, the result remains the typed `RECEIVED_UNBOUND` partial-effect state and maps through unchanged `ProvisionSemantics` to `FAILED_AFTER_APPLY`. An absent binding alone does not establish that outcome.

## Canonical compiler selection and admission

References must own one thin canonical selector and post-compile admission boundary before any EEA-3 host adapter may be configured. The current fixture's manually constructed binding remains immutable historical evidence and must continue to fail closed against canonical compiler output.

- The selector produces exactly the canonical PDF-provision `task_identity`, canonical EFFECTFUL `method_boundary_identity`, existing owner descriptor, and existing owner manifest required by `WorkflowEffectfulTaskMethodImplementationSelection`.
- `WorkflowCompiler` remains the only producer of `WorkflowEffectfulTaskMethodImplementationBinding` and the enclosing `WorkflowExecutionPlanClosure`.
- Post-compile admission requires exact selection-to-binding equality, derived binding content identity, task path, transition name, contract version, and object-identity membership in the admitted root plan's effectful binding tuple.
- Admission rejects substituted Task source, method boundary, descriptor, manifest, implementation revision, source-bundle digest, plan, task path, transition, contract version, request role, staged target, and source observation.
- The selector and admission layer create no receipt, binding, storage, observation, outcome, reconciliation, cancellation, or provider semantics and add no identity alias for the historical fixture.

## References-owned Workflow adapters

| Adapter | Required behavior | Forbidden behavior |
| --- | --- | --- |
| `InputMaterializer` | Materialize the one exact bounded owner intent-reference payload from the admitted application request, opaque staged-document observation handle, exact capability identities, and explicit authorization reference; return payloads matching the compiler descriptor exactly. | No owner preparation or entry, no staged stream open, no authority minting, no occurrence or attempt creation, and no path, PDF byte, credential, or live capability in the payload. |
| `TaskMethodHost` | Expose the exact admitted compiler binding and owner loader; adapt Workflow `prepare` to the existing References intent registration; adapt Workflow `start` to the existing References `start` under the separately supplied owner runtime and grant. | No rewritten binding or intent, no automatic retry, no direct call to `ProvideReferencePdf.provide`, no reconciliation or cancellation hidden inside Workflow `start`, and no synthetic effect during pre-effect verification. |
| `OwnerRecordLoader` | Load exact retained intent and outcome records by opaque owner reference from the existing attempt journal and reconstruct the exact Workflow `RetainedIntent` or `RetainedOutcome`. | No owner invocation, state observation, reconciliation, cancellation, repair, mutation, classification, or fallback to a different attempt. |
| Outcome discovery | Query the unchanged attempt journal for the exact attempt named by the retained intent and return an explicit absent or exact retained-outcome result and opaque reference. It supports evidence retained after lost response, owner-controlled reconciliation, or owner-controlled pre-entry cancellation. | No call to `prepare`, `start`, `reconcile`, or `cancel_before_entry`; no SQL-state classification outside `ProvisionSemantics`; no inferred `KNOWN_NOT_APPLIED`; and no outcome fabrication from missing data. |

The adapters may add query indexes, reference encodings, and nominal wrappers only when they preserve the existing journal as the sole owner evidence authority. They may not rewrite historical rows or create a second attempt ledger. Owner reconciliation and cancellation remain explicit References application operations. Their exact retained outcomes become discoverable only after those owner operations complete.

## EEA-4 composition sequence

1. Bootstrap resolves one reviewed workspace, exact Workflow and References revisions or artifacts, the configured operation, explicit operator initiation, explicit application and attempt grants, and one opaque staged-document observation handle.
2. References canonical selection supplies the exact compiler selection. `WorkflowCompiler` emits the binding and closure, and References post-compile admission retrieves the exact plan-owned binding.
3. Bootstrap constructs `WorkflowEffectfulPlan`, configures one local disposable `RunHistoryRepository`, one References `InputMaterializer`, and one References `TaskMethodHost` for the exact binding, then supplies the run identity and opaque authorization reference to `WorkflowEffectfulEngine`.
4. Workflow EEA-3 reconstructs the marking, selects the transition, derives and retains the occurrence identity, asks the materializer for bounded inputs, derives request commitment and attempt identity, and constructs the exact SDK intent.
5. The References host adapter maps Workflow `prepare` to the existing owner intent registration and returns an exact opaque owner intent reference. Workflow appends the intent link; only a direct new append permits the later possible-entry `start` call.
6. When separately authorized, Workflow calls the References `TaskMethodHost.start` once. If the exact retained outcome returns, EEA-3 validates and links it through existing behavior.
7. If the response is lost, or if References later performs explicit query-only reconciliation or pre-entry cancellation through its own application boundary, References outcome discovery returns the exact already-retained outcome without invoking any owner operation.
8. Workflow's EEA-4 pure evidence-admission seam validates the discovered retained outcome against the admitted plan, unmatched intent, occurrence, attempt, binding, and owner references and produces the exact `OutcomeLinked` event candidate. Bootstrap's local history adapter compare-and-appends it and resolves acknowledgement by exact readback.
9. Normal Workflow replay loads the exact owner records, pauses unchanged for non-success, or re-admits and commits `SUCCEEDED` through deterministic CPN refiring. No owner operation is invoked during replay.
10. Bootstrap projects bounded status from exact Workflow technical results and selected owner outcome metadata without inferring owner success, repairing state, or storing a duplicate attempt journal.

## Owner-outcome discovery and linkage rules

- Discovery is permitted only for a verified generic history ending in the exact unmatched `IntentLinked` record and the exact References owner intent reference.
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

1. Workflow pure evidence-admission seam and owner-free tests.
2. References canonical selection and post-compile admission with no owner host invocation.
3. References nominal materializer, host, loader, and query-only discovery adapters with pre-effect tests that never call `start`, `reconcile`, `cancel_before_entry`, or `ProvideReferencePdf.provide`.
4. Bootstrap configuration, grants, local generic-history adapter, lifecycle, wiring, and safe projection with fake ports only.
5. Joined pre-effect conformance through canonical compile, plan admission, EEA-3 identity derivation, real References materialization and `prepare`, exact intent linkage, retained non-effect evidence admission, replay, substitution rejection, cleanup, and an asserted zero owner `start` count.
6. Independent pre-effect review and only then a separate prospective operator request for exactly one local synthetic `%PDF-` effect. The request must identify exact fixture bytes and digest, expected receipt and binding mutations, command, cleanup, stop conditions, and response-loss limit.
7. If and only if authorized, one later execution may cross `TaskMethodHost.start` once. Tests and review after that execution reuse retained evidence and replay; they may not obtain additional effects under the same authorization.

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
- References owner source: `experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/` at merge `ecfffa59d67b0c3d390bac4faba106ef43390373`.
- Bootstrap predecessor compiler/runtime route: `specs/json/tasks/projectkoios/bootstrap/routing/workflow/effectful/compiler/runtime/owner/acceptance.json`.
- Bootstrap predecessor owner-fixture route: `specs/json/tasks/workflow-references-consumption-routing.json`.
- Bootstrap predecessor fake contract: `specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json`.
