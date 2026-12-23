<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json. -->

# Workflow integration

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json`](../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.workflow`
- Architecture version: `0.2.2`
- Status: **Draft**
- Source SHA-256: `62b1085fd1738c37acd0b1cfa058c4b2b586dd3aafe8380946f3a1618413c2b1`

## Responsibility

`projectkoios.bootstrap.integrations.workflow` is the Bootstrap application-composition boundary for a Workflow-owned engine and explicitly selected operation-owner adapters. Bootstrap owns reviewed configuration, explicit grants, one local generic-history adapter, application lifecycle, wiring, and safe status projection. It does not define Workflow scheduling or history semantics, construct substitute compiler bindings, classify owner state, or become a second effect host.

## Exact EEA-4 inputs

| Evidence | Exact identity | Established scope |
| --- | --- | --- |
| Workflow EEA-3 | Merge `55071544bbecc698d6284ef8259993fea39d6957`, tree `ba34fb6abb514f63659c8300481788b24be878eb` | Compiler-plan admission, deterministic occurrence and attempt identities, append-only generic run history, nominal `InputMaterializer`, `TaskMethodHost`, and `OwnerRecordLoader` boundaries, one CPN scheduling truth, possible-entry fencing, exact outcome linkage when `start` returns, and pure retained replay over a non-effecting fake host. |
| Current References package baseline | PR #42 merge `d9bf7d044eb7b9aad3cb1276f3925652d9a21622`, tree `044998889e0ec428efbe4f8eef194bf8bf92baa2` | Current merged References `main` package authority at review time. Any later owner implementation must admit and revalidate the then-current exact References revision or artifact rather than assume this snapshot or the historical fixture is still current. |
| Historical References owner fixture | Merge `ecfffa59d67b0c3d390bac4faba106ef43390373`, tree `8c71adce85d772797330fd81bfd466c90dc9ceae` | Immutable historical evidence for the PDF-provision owner request, attempt journal, stable start behavior, `ProvisionSemantics`, query-only reconciliation, pre-entry cancellation, and synthetic local `%PDF-` effect fixture, using a manually constructed compiled-plan-like binding. |
| Predecessor compiler/runtime acceptance | Workflow merge `d89fb49da4f670e2c8b5d6d25a00d9bafa881ac8` | Compiler-emitted binding continuity through the pre-EEA-3 lifecycle APIs without owner execution. It remains predecessor evidence and is not the current engine boundary. |

Workflow EEA-3 and the current exact References package baseline are architecture inputs, not joined conformance evidence. The older `ecfffa59` fixture remains historical owner evidence only. Future implementation must select and revalidate the then-current exact References source or artifact, author and validate a canonical PDF-provision Task source, and prove compatibility before any adapter or effect is admitted.

## Ownership boundaries

| Owner | Retained authority |
| --- | --- |
| Workflow | Compiler closure and binding production, exact plan admission, deterministic occurrence and attempt identity derivation, CPN scheduling and firing, generic run-history records and repository port, nominal closed preparation/start-eligibility and final start-authorization-admission contracts with the pre-start engine branch, exact correlation validation for those results, pure outcome-evidence validation, complete `HistoryEvent` construction, compare-and-append/conflict/indeterminate/exact-readback orchestration, intent construction, success admission, effectful replay, the closed owner-outcome taxonomy, and the generic automatic-redispatch predicate. |
| References | Canonical PDF-provision Task-source authoring and validation, identities derived from that exact source and method, owner selection and admission, owner descriptor and manifest, owner request and payload meaning, `InputMaterializer`, `TaskMethodHost`, and `OwnerRecordLoader` adapters, durable prepare-registration evidence, the owner derivation of the closed start disposition, entry-time state and authority recheck, owner outcome discovery, effect authority, `ProvisionSemantics`, durable attempt journal, provider and storage behavior, query-only reconciliation, pre-entry cancellation, and domain acceptance. |
| Bootstrap | Exact compatible revision configuration, canonical repository-workspace resolution, explicit operator initiation and scoped application grants, the concrete final start-authorization-admission adapter and grant lifecycle for this application, one local disposable generic-history adapter, process lifecycle, adapter wiring, bounded transport, and safe application-facing status projection. |

Composing these authorities in one Bootstrap process does not transfer them. A configured operation, successful compile, CPN marking, matching digest, UI action, or operator presence is not by itself an owner authorization or effect-entry grant.

## Required Workflow pre-start admission seam

Workflow EEA-3 `TaskMethodHost.prepare` returns only `RetainedIntent`, treats `AuthorizationReference` as opaque correlation, and a directly appended generic `IntentLinked` record currently leads immediately to the public `TaskMethodHost.start` call. EEA-4 therefore requires two Workflow-owned nominal closed inputs to one pre-start engine branch before any References adapter is implemented: a preparation/start-eligibility result and a final application/effect start-authorization admission. The preparation contract may be returned by `prepare` or by one immediately following final query-only eligibility operation, but it must provide the exact retained intent plus durable owner-supplied start disposition through a public nominal value rather than an opaque-reference convention.

- The closed disposition distinguishes newly registered and pristine owner evidence from existing or duplicate registration, prior owner start claim, prior owner entry, prior owner outcome, and indeterminate owner evidence. References derives that disposition from its unchanged journal and semantics; Workflow does not inspect SQL or classify owner state.
- Workflow owns a final non-effecting start-authorization-admission port and closed result with `ADMITTED`, `NOT_ADMITTED_OR_STALE`, and `INDETERMINATE` families. The application or authority owner supplies the concrete adapter and evaluates current grants at invocation time; `AuthorizationReference` remains opaque correlation and never proves permission by itself.
- The final authorization result is correlated exactly to the run, plan-owned binding, occurrence, attempt, retained intent, and `AuthorizationReference`. It is evaluated immediately before public start, is not a reusable authority token, contains no credential, and maps missing, revoked, or expired grants to `NOT_ADMITTED_OR_STALE` and unavailable or failed checks to `INDETERMINATE`.
- Workflow may call public `TaskMethodHost.start` only when the generic `IntentLinked` append was directly `APPENDED`, the exact preparation/start-eligibility result is newly registered and pristine, and the immediately evaluated final start authorization is `ADMITTED`.
- Every existing, duplicate, prior-activity, indeterminate, not-admitted-or-stale authorization, indeterminate authorization, lost-link, idempotent-link, or indeterminate-link partition stops before public `TaskMethodHost.start` with `WAITING_FOR_OWNER_EVIDENCE` or another closed technical result suitable for query-only owner discovery. Exceptions, preflight-only Bootstrap checks, and freshness encoded only inside opaque references are not policy branches.
- The eligibility result does not mint effect authority. The owner adapter rechecks exact owner state and authorization at actual entry. Restart remains fenced by retained generic history and never converts an earlier preparation result into a new start opportunity.
- Workflow performs no owner-outcome discovery, reconciliation, cancellation, or owner-state interpretation. It may invoke the nominal query-only start-eligibility operation when that implementation shape is selected, but only References derives the returned disposition. Outcome discovery and recovery remain explicit References or application operations after Workflow stops without calling `start`.

## Required Workflow evidence-admission seam

EEA-3 intentionally stops at `WAITING_FOR_OWNER_EVIDENCE` when generic history contains an exact intent link but no exact owner-outcome reference. EEA-4 therefore requires a Workflow-owned evidence-admission boundary with two explicit layers: a pure validator for already-retained owner evidence, and a public Workflow operation that constructs the complete generic `HistoryEvent` and owns append acknowledgement orchestration. Given the admitted plan, complete verified history prefix, exact plan-owned binding, retained intent, retained outcome, and opaque owner references, the pure layer validates every correlation without I/O. The public operation then derives the `OutcomeLinked` body, history key, expected head, event key, contiguous sequence, predecessor link, and complete `HistoryEvent`, calls the configured `RunHistoryRepository`, and resolves appended, idempotent, conflict, indeterminate, and exact-readback results under Workflow semantics.

- The seam calls no owner `prepare`, `start`, `reconcile`, cancellation operation, provider, storage mutation, or state classifier. It does not perform outcome discovery. References or another operation owner supplies already-retained evidence through its query-only adapters.
- The boundary reuses the existing `OutcomeLinked` body, `HistoryEvent`, `validate_effectful_task_method_outcome`, success admission, replay, and `RunHistoryRepository` contract. It introduces no second outcome taxonomy, scheduler, attempt store, or owner journal.
- The pure validator accepts only one currently unmatched intent. It rejects an absent intent fence, a substituted plan or binding, a mismatched owner reference, an outcome for another occurrence or attempt, and any history that already contains an outcome link for that attempt.
- The same public Workflow operation links an outcome retained after a lost `start` response, after an owner-controlled query-only reconciliation, or after owner-controlled pre-entry cancellation. Reconciliation and cancellation remain outside Workflow; only their exact retained outcomes cross the operation.
- Bootstrap owns only the concrete `RunHistoryRepository` adapter, its configuration, and lifecycle. Bootstrap calls the public Workflow operation but never constructs `OutcomeLinked` or `HistoryEvent`, derives event sequence or predecessor identity, interprets append status, or reproduces Workflow conflict and exact-readback semantics.

## Integration invariants

- Every executable integration consumes the exact binding emitted by `WorkflowCompiler`. Bootstrap may not manually construct, rewrite, alias, or migrate Task, method-boundary, plan, transition, occurrence, attempt, intent, or outcome identities.
- Workflow EEA-3 derives occurrence identity, attempt ordinal zero, request commitment, and attempt identity from the admitted plan, current marking, verified history, materialized inputs, and explicit authorization reference. Bootstrap supplies the run identity, authorization reference, configuration, and adapters; it does not invent Workflow occurrence or attempt values.
- Bootstrap may compose owner-approved adapters, but it may not duplicate References state classification, stable-start behavior, durable attempt journal, provider semantics, reconciliation rules, cancellation policy, or Workflow generic-history envelope and append semantics.
- Owner `start` requires a Workflow-visible nominal closed preparation/start-eligibility result carrying the exact retained intent and a newly registered and pristine owner disposition, a directly new generic `IntentLinked` append, and an immediately evaluated, exactly correlated final start-authorization result of `ADMITTED`. The owner rechecks state and authority at actual entry; neither readiness nor admission result mints owner authority.
- Duplicate or existing registration, prior owner activity, indeterminate owner evidence, not-admitted-or-stale or indeterminate final authorization, or a lost or non-new generic intent-link acknowledgement must stop before public `TaskMethodHost.start`, produce exactly zero starts, expose a closed waiting or technical result for exact outcome discovery, and remain stopped unless a separately authorized owner reconciliation is required and allowed. No exception, preflight-only check, or opaque-reference encoding substitutes for the nominal branch.
- Workflow payloads and Bootstrap transports remain bounded and path-free. They contain no source URL, raw path, PDF or other document bytes, credentials, provider capability, private owner request, or live file or stream handle.
- Replay loads retained binding, intent, and outcome evidence and invokes Workflow's pure replay and success-admission behavior without owner `prepare`, `start`, reconciliation, cancellation, or provider access.
- The generic predicate still blocks automatic replacement dispatch after `SUCCEEDED`, `FAILED_AFTER_APPLY`, or `AMBIGUOUS`. `REJECTED_BEFORE_EFFECT` and `KNOWN_NOT_APPLIED` do not block that predicate, but no outcome authorizes another attempt and EEA-4 creates no higher attempt ordinal.
- Concrete repository paths, task roots, Pi sessions, browser state, Git mutation, configuration, application grants, process state, and local adapter lifecycle remain Bootstrap-owned and do not enter reusable Workflow semantics.

## Serial pre-effect delivery

1. Workflow first adds and independently verifies the nominal closed preparation/start-eligibility and final start-authorization-admission contracts with the pre-start engine branch, pure exact owner-outcome evidence validation, and the public Workflow-owned complete-history-event append operation with conflict, indeterminate, and exact-readback handling. Tests use only non-effecting fake hosts and authorization adapters and no owner effect.
2. References then authors and validates one canonical PDF-provision Task source and EFFECTFUL method against the then-current exact References revision or artifact. The source and method derive the canonical Task and method-boundary identities; historical manual identities and bindings remain immutable and fail closed.
3. References then adds and verifies selection from those source-derived identities and post-compile admission of the exact plan-owned binding.
4. References then implements the nominal `InputMaterializer`, `TaskMethodHost`, and `OwnerRecordLoader`, the owner side of Workflow's closed preparation/start-eligibility contract, durable prepare-registration evidence, and query-only outcome discovery around unchanged `ProvisionSemantics` and the attempt journal. Pre-effect tests may prepare isolated owner evidence but may not call public owner `start` or enter the PDF effect.
5. Bootstrap then implements exact configuration, explicit grants, the concrete final start-authorization-admission adapter and grant lifecycle, one local disposable generic-history adapter, lifecycle, wiring, and safe status projection without importing owner SQL, storage, observation, or classification logic.
6. A joined pre-effect conformance slice compiles the canonical source, admits the exact plan member, derives EEA-3 identities, materializes inputs, exercises every closed preparation/start-eligibility and generic-link partition, prepares and links the exact intent, exercises substitution rejection and pure evidence admission with retained non-effect evidence, and proves zero owner `start` calls.
7. Only after independent review of all pre-effect evidence may the operator receive a separate prospective authorization request for exactly one bounded local synthetic `%PDF-` owner effect. No architecture or implementation approval substitutes for that authorization.

## Reviewed evidence slices

- The [external-effect adapter contract](external-effect-contract/index.md) is predecessor, test-only evidence against an earlier Workflow development-run boundary. Its disposable fake facility is not an EEA-3 `TaskMethodHost` and is not a production owner host.
- The [Reference PDF provision — Workflow host composition](reference-pdf-provision/index.md) document defines the exact EEA-4 owner composition and its serial pre-effect gates.
- The compiler/runtime owner-acceptance route remains immutable predecessor routing for Workflow merge `d89fb49d`; it is not evidence that References implements the EEA-3 nominal ports or that owner outcomes can be discovered and linked after a lost response.

## Operational gates

- This architecture authorizes no dependency mutation, runtime implementation, owner `start`, reconciliation call, cancellation call, synthetic or real effect, release, deployment, publication, or production adoption.
- Every owner-repository implementation requires separate authorization, an exact task context, a clean owner worktree, owner-local validation, and independent review.
- The later one-effect request must name the exact revisions and artifacts, `%PDF-` fixture digest and byte count, application grants, command, expected local mutations, cleanup, stop conditions, and recovery limits before execution.
- Production adoption remains outside EEA-4 and requires separately reviewed durable adapters, operational authority, recovery policy, security review, release, deployment, and owner acceptance.

## Source and evidence mapping

- Workflow EEA-3 architecture and implementation: `docs/tasks/integrations/effectful_workflow_execution_architecture.md` and `src/python/projectkoios/workflow/execution/effectful/` at merge `55071544bbecc698d6284ef8259993fea39d6957`.
- Current References package snapshot at review time: PR #42 merge `d9bf7d044eb7b9aad3cb1276f3925652d9a21622`, tree `044998889e0ec428efbe4f8eef194bf8bf92baa2`; later implementation must revalidate its then-current exact revision or artifact.
- Historical References owner-fixture source: `experimental/references_workflow/python/src/references_workflow/documents/pdf/provision/` at merge `ecfffa59d67b0c3d390bac4faba106ef43390373`.
- Bootstrap predecessor contract: `python/src/projectkoios/bootstrap/integrations/workflow/contract_command.py` and `scripts/verify-workflow-external-effect-contract`.
- Bootstrap predecessor routing: `specs/json/tasks/workflow-references-consumption-routing.json` and `specs/json/tasks/projectkoios/bootstrap/routing/workflow/effectful/compiler/runtime/owner/acceptance.json`.
