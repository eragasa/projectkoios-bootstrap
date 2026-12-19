<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json. -->

# Reference PDF provision — Workflow host composition

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json`](../../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.workflow.reference-pdf-provision`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `4b23f47eb8d661a273601467a8e8e53474a1699fef27428923ca29bcfc36f187`

## Parent relationship

The [Workflow integration parent](../index.md) owns the shared Bootstrap, Workflow, and owner-composition boundaries. This document defines the first concrete owner-backed composition design for the References PDF-provision pilot.

## Pilot identity and evidence

| Evidence | Exact identity | Established scope |
| --- | --- | --- |
| References owner fixture | Merge `ecfffa59d67b0c3d390bac4faba106ef43390373`, tree `8c71adce85d772797330fd81bfd466c90dc9ceae`, task `projectkoios.tasks.references.workflows.documents.pdf.provision#implement-effectful-owner-fixture` | Isolated durable owner-host behavior using synthetic local PDF input and manually declared compiled-plan-like identities. |
| Workflow compiler/runtime acceptance | Merge `d89fb49da4f670e2c8b5d6d25a00d9bafa881ac8`, tree `1add31bc6ff5f7c4fcf28f3b5c69d85a904008d3` | Compiler-emitted binding continuity through existing intent, outcome, replay, admission, and redispatch APIs without invoking the References effect. |

These are separate evidence sets. They do not yet prove joined external-owner conformance, production execution, deployment, publication, global exactly-once behavior, or a released compatible artifact chain.

## Selected owner operation

- Operation: `projectkoios.references.document.reference.intake.provide-pdf@1`.
- Implementation revision: `projectkoios.references.workflows.documents.pdf.provision.sqlite-sha256@1`.
- Domain action: `projectkoios.references.document.reference.intake.action.ProvideReferencePdf.provide(request=..., stream=...)`.
- Workflow-facing owner boundary: `ReferenceDocumentProvisionHost.prepare`, `start`, `reconcile`, and `cancel_before_entry` in the References experimental fixture.
- Bootstrap composes the owner host boundary. It does not dispatch directly to `ProvideReferencePdf.provide`, substitute `ReceivePdf`, or split receipt and binding into separate Workflow effects.

The owner action receives the PDF before explicitly binding the selected collection and citekey. When explicit binding reports a conflict after durable receipt, the result is the typed `RECEIVED_UNBOUND` partial-effect state, not a transaction to roll back across filesystem and SQLite boundaries. An absent binding by itself does not establish that outcome.

## Composition sequence

1. Bootstrap resolves one reviewed repository workspace, configured References operation, explicit operator interaction, and opaque staged-document observation handle.
2. An owner-reviewed References selection adapter supplies the exact `WorkflowEffectfulTaskMethodImplementationSelection` compiler input: canonical `task_identity`, canonical EFFECTFUL `method_boundary_identity`, owner descriptor, and owner manifest. Implementation revision, source-bundle digest, bounded roles, and byte limits remain inside those admitted owner records rather than becoming additional selection fields.
3. `WorkflowCompiler` consumes that selection and emits one `WorkflowEffectfulTaskMethodImplementationBinding` containing `content_identity`, `task_identity`, `method_boundary_identity`, `task_path`, `transition_name`, `descriptor`, `manifest`, and `contract_version`.
4. Post-compile admission first checks selection-to-binding equality, then retrieves the exact binding from the admitted `WorkflowExecutionPlan.effectful_task_method_bindings` closure. Enclosing-plan membership is separate from binding fields.
5. A separately reviewed runtime producer supplies the caller-owned `occurrence_identifier`, `attempt_identifier`, and `attempt_ordinal`. The binding contains none of those values. Bootstrap may transport them but may not invent, alias, or rewrite them.
6. The admitted binding and runtime-produced occurrence and attempt values are injected unchanged into `ReferenceDocumentProvisionHost`. The host constructs the intent through Workflow's lifecycle helper and registers it durably in the owner attempt store before owner operation entry. Any separate generic Workflow history repository is an application-composed concern and does not replace or duplicate that owner journal.
7. Bootstrap composes dispatch to `ReferenceDocumentProvisionHost`; the host enforces References start-key, request-collision, authority, staging, owner-entry, and evidence rules.
8. References observes and classifies owner state through the sole executable `ProvisionSemantics` matrix and constructs the bounded owner outcome. Inside the owner-host boundary, Workflow's pure correlation validator or success-admission function checks the exact binding, intent, outcome, occurrence, and attempt contracts before the host appends immutable owner observation and outcome evidence.
9. Replay means the owner or application loads retained binding, intent, and outcome evidence and calls Workflow's pure revalidation or success re-admission again with no owner invocation. The Workflow library does not independently provide persistence, loading, scheduling, or dispatch.
10. Bootstrap projects bounded application status without inferring owner success, repairing owner state, or storing a duplicate References attempt journal.

## Canonical selection and admission prerequisite

Joined owner execution is blocked until References owns and reviews a thin canonical selection and admission seam. The current fixture hashes synthetic literals and manually constructs a compiled-plan-like binding. Workflow acceptance proves that those unchanged synthetic identities correctly fail closed against compiler-derived identities.

- Before compilation, an owner-approved selection adapter must produce exactly the canonical `task_identity`, canonical EFFECTFUL `method_boundary_identity`, owner descriptor, and owner manifest required by `WorkflowEffectfulTaskMethodImplementationSelection`. The descriptor and manifest retain the implementation revision, source-bundle digest, input, output, error, evidence, and byte-bound contracts.
- After compilation, owner admission must check selection-to-binding equality across task identity, method identity, descriptor, and manifest; verify the binding's derived content identity, task path, transition name, and contract version; and retrieve that exact binding from the admitted execution-plan closure.
- A separate joined-execution prerequisite must identify and review the runtime producer of occurrence identifier, attempt identifier, and attempt ordinal. Those values enter intent construction after binding admission and are not compiler-selection or binding fields.
- The complete path must reject selection, binding, plan membership, occurrence, attempt, descriptor, manifest, implementation, request, and source substitutions.
- It may be a thin owner-approved selector and conformance test; it must not create new receipt, binding, storage, observation, or outcome-classification semantics.
- Synthetic fixture identities and retained attempts remain immutable historical evidence. They are not rewritten, aliased, regenerated, or migrated to make joined acceptance pass.

## References-owned invariants

- PDF header, SHA-256, byte-size, staged-source, and capability checks; collection membership; one-to-one citekey binding; collection and citekey provenance; and the complete private owner request.
- Start-key derivation, request-digest collision behavior, atomic start claim, effect-entry evidence, authority admission, and constructor-bound SQLite and SHA-256 storage adapters.
- The closed `ProvisionSemantics` matrix used in live execution and replay, including ordinary pre-entry rejection, known non-application, conclusive partial application, ambiguity, stale prior-ambiguity rejection, and exact retained replay.
- `BOUND` and `ALREADY_BOUND` map to `SUCCEEDED`; `RECEIVED_UNBOUND` or conclusive partial application maps to `FAILED_AFTER_APPLY`; uncertain attribution remains `AMBIGUOUS`.
- Observation and reconciliation are query-only with respect to the owner effect. They do not invoke, repair, roll back, bind, redispatch, or mutate PDF custody, receipt, or binding state. Reconciliation may append immutable owner observation and outcome evidence and cites the latest ambiguity.
- Cancellation is accepted only before start claim and owner entry and does not claim that owner authority has been checked.

## Bootstrap-owned composition

- Select the configured owner operation and exact compatible contract revisions for one application workspace.
- Resolve explicit operator interaction, authentication or scoped application grants, and opaque staged-document observation handles without putting paths, credentials, bytes, streams, or live capabilities into Workflow payloads.
- Compose Workflow and owner ports, process lifecycle, bounded application storage and dispatch adapters, and safe status transport without redefining either owner's semantics.
- Correlate the exact References receipt and attempt evidence with the exact Workflow intent and attempt for application presentation.
- Fail closed when owner authority, canonical selection, exact pin compatibility, binding identity, or evidence correlation is absent or different.

Bootstrap does not implement PDF intake, collection binding, owner attempt classification, SQL observation, automatic retry, repair, rollback, cancellation policy, effect-grant minting, or a generic Workflow worker.

## Payload, authority, and limits

- Workflow and Bootstrap records use opaque identities and bounded selected metadata. They contain no source URL, raw path, PDF bytes, credentials, provider data, owner capability, or complete private References request.
- The retained fixture limits remain request 16 KiB, intent reference 4 KiB, receipt 8 KiB, partial-effect error 8 KiB, and attempt evidence 16 KiB unless References separately reviews a compatible evolution.
- A CPN marking, UI approval, type match, digest match, successful compile, or available staged object is not a References authorization.
- Workflow's generic predicate blocks automatic replacement dispatch after `SUCCEEDED`, `FAILED_AFTER_APPLY`, or `AMBIGUOUS`. `REJECTED_BEFORE_EFFECT` and `KNOWN_NOT_APPLIED` do not block that predicate, but neither outcome authorizes another attempt. Repair or another attempt after any retained result remains outside this pilot and requires a separate References policy and authorization; a new Workflow attempt identity alone is insufficient because the stable owner start key and retained target evidence still apply.

## Nonclaims and execution gate

- This architecture is composition design only. It authorizes no References or Workflow mutation, dependency update, effect execution, provider access, release, deployment, publication, catalog promotion, or owner cutover.
- The first joined conformance proof remains local and synthetic and must demonstrate canonical source to compiler binding to owner prepare, exact replay, and fail-closed synthetic and substitution cases before any effect is authorized.
- The pilot does not establish arbitrary asset support, generic document provisioning, automatic ingestion readiness, a production-safe worker, or a durable generic effect host.

## Evidence mapping

- Bootstrap route: `specs/json/tasks/workflow-references-consumption-routing.json`.
- Bootstrap compiler/runtime route: `specs/json/tasks/projectkoios/bootstrap/routing/workflow/effectful/compiler/runtime/owner/acceptance.json`.
- Bootstrap predecessor fake contract: `specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json`.
- References owner source: `experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/` at merge `ecfffa59d67b0c3d390bac4faba106ef43390373`.
- Workflow acceptance source: `tests/projectkoios/workflow/compilation/test__ReferencesPdfProvisionCompiledBindingAcceptance__workflow_compiler__acceptance.py` at merge `d89fb49da4f670e2c8b5d6d25a00d9bafa881ac8`.
