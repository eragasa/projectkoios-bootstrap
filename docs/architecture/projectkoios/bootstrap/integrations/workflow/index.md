<!-- Generated from specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json. -->

# Workflow integration

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json`](../../../../../../specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.integrations.workflow`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `3f4aa66b1bc0eb183d5ef139fbbceda41606d41e8373c3990feb7f6d4b5b15cd`

## Responsibility

`projectkoios.bootstrap.integrations.workflow` is the Bootstrap application-composition boundary for using Workflow-owned compilation and runtime contracts with explicitly selected owner operations. Bootstrap resolves its configured repository workspace, operator interaction, application lifecycle, staged owner handles, and safe status projection. It does not define Workflow source semantics, construct substitute plan bindings, classify owner state, or become a second workflow engine.

## Ownership boundaries

| Owner | Retained authority |
| --- | --- |
| Bootstrap | Configured owner-operation nomination, canonical repository-workspace resolution, explicit operator interaction, application port composition, process lifecycle, bounded transport, and safe application-facing status projection. |
| Workflow | Task and Workflow compilation, compiler-emitted implementation bindings, CPN scheduling semantics, nominal occurrence and attempt fields, binding-to-intent and intent-to-outcome correlation validation, success admission, pure revalidation and re-admission, the closed outcome taxonomy, and the generic automatic-redispatch predicate. Workflow merge `d89fb49da4f670e2c8b5d6d25a00d9bafa881ac8` does not provide an occurrence or attempt allocator, persistence service, dispatcher, or owner-state reconciliation policy. |
| Operation owner | Domain request and result meaning, effect authority, implementation manifest admission, provider or storage behavior, durable owner evidence, owner-state observation and classification, cancellation authority, and domain acceptance. |

Composing these authorities in one Bootstrap process does not transfer them. A configured operation, successful compile, CPN marking, matching type, digest, UI action, or operator presence is not by itself an owner authorization or effect grant.

## Integration invariants

- Every executable integration consumes the exact binding emitted by `WorkflowCompiler`; Bootstrap may not manually construct or rewrite a binding or invent, alias, or rewrite Task, method-boundary, plan, transition, occurrence, or attempt identity values. Joined execution requires one explicitly reviewed runtime producer for the caller-supplied occurrence identifier, attempt identifier, and attempt ordinal; Bootstrap may transport those values only through that reviewed contract.
- Bootstrap may compose owner-approved adapters and storage or dispatch ports, but it may not duplicate an owner's state classifier, durable attempt ledger, provider client semantics, retry policy, or reconciliation rules.
- Workflow payloads and Bootstrap transports remain bounded and path-free. They contain no raw source path, source URL, PDF or other document bytes, credentials, provider capability, or live file or stream handle.
- Exact compatible Workflow, SDK, Mothership, and owner-contract revisions are admission evidence. A dependency update is reviewed independently and is not implied by an architecture document or passing source-level contract test.
- Replay means an owner or application loader supplies retained binding, intent, and outcome evidence to Workflow's pure revalidation and success re-admission functions without reinvoking the owner operation. The generic predicate blocks automatic replacement dispatch after `SUCCEEDED`, `FAILED_AFTER_APPLY`, or `AMBIGUOUS`; `REJECTED_BEFORE_EFFECT` and `KNOWN_NOT_APPLIED` do not block that predicate but do not themselves authorize another attempt.
- Concrete repository paths, task-document roots, Pi sessions, browser state, Git mutation, and application configuration remain Bootstrap-owned and are not placed into reusable Workflow semantics.

## Reviewed evidence slices

- The [external-effect adapter contract](external-effect-contract/index.md) is predecessor, test-only evidence against the earlier Workflow development-run boundary. Its disposable fake facility is not a production owner host.
- The [Reference PDF provision — Workflow host composition](reference-pdf-provision/index.md) document defines the first owner-backed composition design. It keeps the merged References owner fixture and the Workflow compiler/runtime acceptance as separate evidence sets until canonical owner selection and admission are proved.

## Operational gates

- Architecture review does not authorize dependency mutation, joined execution, provider access, effect dispatch, release, deployment, or publication.
- A composed owner pilot requires an owner-reviewed canonical selection and admission seam, an explicitly reviewed occurrence and attempt identity producer, exact cross-repository compatibility evidence, fail-closed substitution tests, and separately authorized execution.
- Production adoption additionally requires the selected owner to satisfy Workflow's host-adoption gate for authority, durable intent, idempotent start behavior, observation, query-only reconciliation, cancellation, restart, response loss, and ambiguity handling.

## Source and evidence mapping

- Bootstrap predecessor contract: `python/src/projectkoios/bootstrap/integrations/workflow/contract_command.py` and `scripts/verify-workflow-external-effect-contract`.
- Bootstrap routing evidence: `specs/json/tasks/workflow-references-consumption-routing.json` and `specs/json/tasks/projectkoios/bootstrap/routing/workflow/effectful/compiler/runtime/owner/acceptance.json`.
- Owner and Workflow implementation source remains in the References and Workflow repositories; Bootstrap architecture links exact merged evidence without copying owner contracts.
