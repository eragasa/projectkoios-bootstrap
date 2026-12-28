<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json. -->

# Workflow integration

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json`](../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.workflow`
- Architecture version: `0.3.0`
- Status: **Draft**
- Source SHA-256: `24887a838371d63a43d57902002f7b383a14eceb223159f9e98efb9edf46a45a`

## Responsibility

`projectkoios.bootstrap.integrations.workflow` is the Bootstrap application-composition boundary for a Workflow-owned engine and explicitly accepted operation-owner adapters. Bootstrap owns reviewed configuration, explicit grants, concrete application adapters, one local generic-history adapter, lifecycle, wiring, and safe status projection. It does not define Workflow scheduling or history semantics, select a product operation that its owner has not accepted, classify owner state, or become a second effect host.

## Current exact evidence

| Evidence | Exact identity | Established scope |
| --- | --- | --- |
| Workflow EEA-3 | Merge `55071544bbecc698d6284ef8259993fea39d6957`, tree `ba34fb6abb514f63659c8300481788b24be878eb` | Compiler-plan admission, deterministic runtime identities, generic history, nominal owner ports, possible-entry fencing, exact returned-outcome linkage, restart, and pure replay. |
| Workflow EEA-4 admission | PR #28 merge `314b5a80147b092bbcf82d4aa10dc141e01822bb` | Reusable nominal preparation and final start-authorization admission, pre-start branching, external retained-outcome admission, and Workflow-owned complete generic-history event construction and append/readback semantics. It does not select or authorize a product owner operation. |
| References PDF-provision compatibility closure | PR #44 merge `e66425151fe1333a2ddb6f0d21e95bd1dc465c9a` | References task `projectkoios.tasks.references.workflows.documents.pdf.provision` version `0.5.0` is `Superseded`. `ProvideReferencePdf`, `ReferenceDocumentBinding`, and the canonical PDF Task-source slices remain compatibility evidence rather than the current product operation. |
| Current References main | PR #45 merge and `main` HEAD `ee42d6c22fa4291df291bed51a66c3870018d610`, tree `23389e1b0821f00bdd56341da54b5d3a96f98fc0` | Provider-neutral reference resolution is available, but its architecture is Draft and explicitly performs no persistence, network access, target inspection, or authority decision. It is not a replacement effectful owner operation. |

## Current owner-boundary correction

- The [Reference PDF provision pilot](reference-pdf-provision/index.md) is superseded and supplies no active Bootstrap execution route.
- Private receipt custody and pre-effect processing intent belong to Applications under the current reviewed owner proposal. References owns reference resolution, bounded availability evidence, and a proposed neutral SourceAsset link.
- The proposed neutral link must correlate the exact citation-control projection item, target snapshot and BibliographyEntry projection, replay-validated resolution outcome, SourceAsset content identity, availability observation, and an opaque Applications pre-effect-intent identity.
- References has accepted no SourceAsset-link actionizer API. Current owner evidence requires a separate References task to define one complete immutable request, accurately named actionizer, closed result, and exact outcomes before implementation.
- Bootstrap must not substitute `ProvideReferencePdf`, `ReceivePdf`, `ReferenceDocumentBinding`, current reference resolution, or a locally invented adapter for that missing accepted operation.

## Retained Workflow capability

Workflow merge `314b5a8` remains a reusable owner-neutral capability. Workflow owns the nominal closed preparation/start-eligibility and final start-authorization results, exact correlation validation, the pre-start branch, pure retained-outcome validation, complete `HistoryEvent` construction, and compare-and-append, conflict, indeterminate, and exact-readback orchestration.

- A concrete application or authority adapter evaluates current grants at invocation time; `AuthorizationReference` remains correlation-only.
- Workflow calls a public owner `start` only after direct-new intent linkage, an owner-supplied newly registered and pristine disposition, and an exactly correlated final authorization result of `ADMITTED`.
- Every non-new, stale, unavailable, indeterminate, or substituted partition stops before public owner start.
- Workflow performs no owner-state classification, outcome discovery, reconciliation, cancellation, custody, availability, SourceAsset-link, or domain-acceptance semantics.

## Ownership boundaries

| Owner | Retained authority |
| --- | --- |
| Workflow | Compiler closure and binding production, plan admission, deterministic execution identities, CPN scheduling, generic history, admission contracts and branching, retained-outcome validation, complete history-event construction, append/readback semantics, replay, and generic redispatch policy. |
| References | Reference and BibliographyEntry semantics, replayed reference resolution, bounded availability evidence, and any future accepted neutral SourceAsset-link operation and its exact owner semantics. |
| Applications | Private receipt custody, pre-effect processing intent, application policy, and the opaque intent lineage required by a future accepted neutral SourceAsset link. |
| Bootstrap | Exact compatible configuration, repository-workspace resolution, explicit operator initiation and application grants, concrete accepted application adapters, one disposable generic-history adapter, lifecycle, bounded transport, and safe status projection. |

Composition does not transfer authority. A configured operation, successful compile, CPN marking, matching digest, retained compatibility fixture, UI action, or operator presence is not an accepted owner operation or effect-entry grant.

## Routing prerequisites

1. References must first accept an owner task and architecture for one complete neutral SourceAsset-link request, actionizer, closed result, persistence boundary, and replay behavior.
2. Applications must expose the reviewed opaque pre-effect-intent lineage and custody boundary required by that accepted References contract without transferring private state.
3. Only then may Bootstrap architecture select the exact operation and route separate owner implementation, adapter, joined pre-effect conformance, and protected-effect authorization tasks.
4. The complete replacement route requires new reviewed task dependencies; no dependency or authorization output from the superseded PDF pilot satisfies them.

## Integration invariants

- Every executable integration consumes an exact binding emitted by `WorkflowCompiler`; Bootstrap constructs no substitute identities or history envelopes.
- No compatibility Task source, fixture descriptor, receipt host, citekey match, filename, title, DOI resemblance, or current resolution result establishes a neutral SourceAsset link.
- Bootstrap transports remain bounded and path-free and contain no source bytes, credentials, provider capability, private request, custody body, or live handle.
- No current task authorizes owner preparation, public owner start, reconciliation, cancellation, provider access, receipt, storage, binding, SourceAsset-link mutation, or synthetic effect.
- Workflow merge `314b5a8` may be consumed by a later accepted operation without changing these owner boundaries.

## Operational gates

- The superseded Reference PDF pilot is closed to implementation, joined conformance, effect authorization, and execution.
- No replacement operation may be inferred from Draft References architecture or compatibility aliases.
- Every owner-repository change requires separate authorization, exact task context, owner-local validation, and independent review.
- Release, deployment, publication, production adoption, provider access, and protected effects remain outside this architecture.

## Source and evidence mapping

- Workflow EEA-3: merge `55071544bbecc698d6284ef8259993fea39d6957`.
- Workflow EEA-4 admission: PR #28 merge `314b5a80147b092bbcf82d4aa10dc141e01822bb`.
- References compatibility closure: PR #44 merge `e66425151fe1333a2ddb6f0d21e95bd1dc465c9a`.
- References provider-neutral resolution: PR #45 merge and `main` HEAD `ee42d6c22fa4291df291bed51a66c3870018d610`.
- Historical owner fixture: merge `ecfffa59d67b0c3d390bac4faba106ef43390373`.
- Bootstrap predecessor fake contract: `specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json`.
