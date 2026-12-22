<!-- Generated from specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json. -->

# Deliver Bootstrap adoption of the Project Koios Workflow engine

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json`](../../../../../../specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/projectkoios/bootstrap/integrations/workflow/engine-adoption.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.bootstrap.integrations.workflow.engine-adoption`
- Document version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `1eb323913689e079ce5e955106ec4e23b783701abd8d5144b07d37b2da97da0f`

## Purpose

Decompose the first Bootstrap Workflow-engine adoption from architecture through owner-specific implementation, independent testing, cross-owner review, and a separately authorized effect-adoption gate. Workflow remains the engine owner, References remains the PDF-provision owner, and Bootstrap remains the application-composition owner.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.bootstrap.integrations.workflow.engine-adoption#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7249e8d31ab454c43944f15bb5aac89118fa8357ddf81f308e58eb84cf9be857` | 6034 |
| `repository-ownership-map` | maps/repositories.md | `4c0eb2c99b3b110a0b6ff9ff59b6614e20704202e8ec8d6c218ef8fa7a753f9d` | 10380 |
| `workflow-integration-architecture` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/index.json | `3f4aa66b1bc0eb183d5ef139fbbceda41606d41e8373c3990feb7f6d4b5b15cd` | 7281 |
| `reference-pilot-architecture` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/reference-pdf-provision/index.json | `4b23f47eb8d661a273601467a8e8e53474a1699fef27428923ca29bcfc36f187` | 14865 |
| `predecessor-effect-contract` | specs/json/architecture/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json | `e4e6a3bf75a4a0ae6b1b22dea380ff16e0bf308e7e176a8956764f2f33f768f4` | 6947 |
| `compiler-owner-acceptance-route` | specs/json/tasks/projectkoios/bootstrap/routing/workflow/effectful/compiler/runtime/owner/acceptance.json | `33b2a56e8c038cf5598f82495cfb8bec63f02600e052386ecf4977e9cdf1ed80` | 15445 |

## Tasks

### `deliver-bootstrap-workflow-engine-adoption` — Deliver Bootstrap adoption of the Project Koios Workflow engine

Define, implement, verify, and review Bootstrap application composition over the Workflow-owned engine and the References PDF-provision owner pilot without moving Workflow or References semantics into Bootstrap.

- Value: `coordination`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The reviewed Bootstrap Workflow parent and Reference PDF provision architecture drafts.
- The merged References owner fixture and Workflow compiler/runtime continuity evidence.
- Repository ownership, protected-operation, and structured-document requirements.

#### Outputs

- A reviewed architecture-to-implementation-to-testing-to-review delivery chain for the first Bootstrap Workflow-engine adoption slice.
- Separately owned Workflow, References, and Bootstrap implementation outputs with one bounded joined synthetic pilot.
- An explicit final gate that distinguishes software evidence from effect-execution and production-adoption authorization.

#### Changes

- Complete architecture ownership and runtime-boundary decisions before implementation.
- Route Workflow-engine implementation to projectkoios-workflow, owner-selection and host changes to projectkoios-references, and application composition to Bootstrap.
- Require owner-specific and joined tests with independent literal oracles and fail-closed substitution coverage.
- Require separate architecture, implementation, test-evidence, and operator adoption reviews.

#### Acceptance

- Every implementation responsibility has exactly one repository owner and an accepted architecture input.
- The joined pilot uses compiler-emitted bindings, reviewed runtime identities, retained owner evidence, and no duplicated engine or owner semantics.
- Testing and review requirements distinguish synthetic software verification from authorized effect execution, release, deployment, and publication.
- Bootstrap contains application composition only and does not become the owner of Workflow engine semantics or References domain behavior.

#### Non-goals

- Implement a second workflow engine, scheduler truth, outcome taxonomy, owner-state classifier, or attempt ledger in Bootstrap.
- Authorize owner mutation, effect execution, provider access, release, deployment, publication, or production adoption through this planning record.
- Treat passing tests or owner review as operator authorization.

### `architecture-finalize-integration-boundary` — Finalize the Workflow integration architecture boundary

Complete the parent-first Bootstrap architecture for Workflow application composition and the References PDF-provision pilot before any dependency or runtime implementation change.

- Value: `clarity`
- Estimated size: `small`
- Requirements bindings: `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `predecessor-effect-contract` (Predecessor test-only external-effect evidence and its limits)

#### Inputs

- The Workflow integration parent draft.
- The Reference PDF provision host-composition draft.
- References- and Workflow-owner architecture review findings.

#### Outputs

- Reviewed parent and pilot architecture documents with exact ownership, evidence, sequence, nonclaims, and operational gates.

#### Changes

- Preserve WorkflowCompiler as the only binding producer and keep selection, binding, plan membership, and intent correlation distinct.
- Preserve References ownership of effect authority, durable owner evidence, state classification, query-only reconciliation, and cancellation.
- Define Bootstrap as the application-composition owner for configuration, explicit operator interaction, port wiring, lifecycle, transport, and safe status projection.
- Record predecessor evidence separately from the joined pilot architecture.

#### Acceptance

- Workflow and References owner reviews report no blocking architecture finding.
- Authoritative JSON and generated Markdown remain byte-current and topology validation passes.
- The documents claim no joined execution, dependency adoption, production host, release, or deployment.

#### Non-goals

- Implement runtime code or change dependencies.
- Resolve protected execution or adoption authorization.

### `architecture-assign-runtime-identity-history` — Assign runtime identity and generic history ownership

Define the exact owner and contract for occurrence identifiers, attempt identifiers, attempt ordinals, generic Workflow run history, retained-record loading, and restart boundaries missing from the compiler/runtime continuity evidence.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The finalized Workflow integration architecture.
- Workflow merge d89fb49 nominal intent and outcome contracts.
- The References owner attempt store and stable-start-key behavior.

#### Outputs

- A reviewed runtime contract assigning every identity-production, generic-history, loading, and restart responsibility to one owner.

#### Changes

- Inventory which values are compiler-produced, caller-produced, owner-retained, or application-retained.
- Define uniqueness, determinism, recurrence, collision, crash, restart, and replay invariants for occurrence and attempt production.
- Separate generic Workflow run history from the References owner attempt journal and prohibit duplicate authorities.
- Define ports rather than embedding concrete Bootstrap, References, Git, Pi, browser, or provider behavior in Workflow semantics.

#### Acceptance

- No required intent field lacks an authorized producer.
- No record has two persistence authorities or an unspecified loader.
- Replay and restart can be described without owner reinvocation or identity regeneration.
- Workflow, References, and Bootstrap owners accept the boundary before implementation.

#### Non-goals

- Choose identifiers from wall-clock time, process-local counters, random implicit state, or mutable UI state without a reviewed contract.
- Make Bootstrap the semantic owner of Workflow occurrences, attempts, or replay.

### `architecture-define-workflow-effectful-execution` — Define the Workflow-owned effectful execution architecture

Define in projectkoios-workflow the engine architecture required to execute compiler-emitted effectful plans without extending the pure-only executor or assigning owner-domain behavior to Workflow.

- Value: `clarity`
- Estimated size: `large`
- Requirements bindings: `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The finalized Workflow integration architecture.
- The accepted runtime identity and history architecture.
- The existing pure-only Workflow executor and effectful lifecycle contracts at reviewed revisions.

#### Outputs

- A Workflow-owned effectful execution architecture defining scheduler authority, runtime services, ports, crash behavior, replay semantics, and exclusions.

#### Changes

- Create and review a separate Workflow-owner architecture record before any engine implementation task.
- Keep the current CPN marking as the sole scheduling truth and define how effectful transition occurrences are selected and advanced without a second scheduler.
- Define occurrence and attempt production according to the accepted identity architecture rather than preassigning those services to Workflow.
- Define intent-before-entry ordering, host-port invocation, outcome validation and success admission, crash-before-entry, possible-entry response loss, restart, retained-record loading, and pure revalidation or re-admission.
- Define persistence and loading as explicit ports with one authority each; do not infer a Workflow database from nominal records.
- Keep owner effect authority, dispatch implementation, state observation, reconciliation, cancellation, and domain evidence outside Workflow engine semantics.
- Explicitly prohibit reuse of `WorkflowPurePlan`, `WorkflowPureExecutor`, or `WorkflowPureReplay` for effectful plans unless a later separately reviewed architecture changes their pure-only boundary.

#### Acceptance

- The architecture identifies one scheduling truth, one producer for every required runtime identity, one persistence authority per record, and one host invocation boundary.
- Effectful execution crash, restart, replay, and terminal-result behavior is defined without owner reinvocation or owner-state inference by Workflow.
- No duplicate scheduler, coordinator, attempt store, outcome taxonomy, reconciliation classifier, or owner adapter is introduced.
- Workflow, References, and Bootstrap owners report no blocking ownership or integration finding.

#### Non-goals

- Implement the effectful engine, owner host, or Bootstrap application composition.
- Change the existing pure-only executor boundary as an incidental shortcut.
- Authorize owner effects, release, deployment, or adoption.

### `architecture-define-owner-selection-admission` — Define canonical owner selection and admission

Specify the References-owned contract that converts one canonical provision Task and method into an exact compiler selection and admits only the matching compiler-emitted binding and plan membership.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The finalized integration architecture.
- The merged synthetic References owner fixture.
- The merged Workflow compiled-binding acceptance and its fail-closed synthetic-identity evidence.

#### Outputs

- A References-owned selection and post-compile admission architecture ready for an owner implementation task.

#### Changes

- Define the exact selection fields: canonical task identity, method-boundary identity, descriptor, and manifest.
- Define binding equality, derived content identity, task path, transition name, contract version, and exact execution-plan closure membership checks.
- Define binding injection into the owner host and attempt store without aliasing or migrating synthetic history.
- Define fail-closed substitution and compatibility behavior across exact owner and Workflow revisions.

#### Acceptance

- The architecture requires only compiler-emitted bindings and rejects manual or rewritten bindings.
- Synthetic fixture identities remain immutable provenance and fail closed.
- No receipt, binding, storage, observation, or ProvisionSemantics behavior is duplicated outside References.

#### Non-goals

- Implement the selector or mutate References under this Bootstrap task.
- Weaken Workflow compiler validation or add identity aliases.

### `architecture-define-bootstrap-host-composition` — Define Bootstrap host composition

Specify Bootstrap-owned configuration, application ports, authorization interaction, process lifecycle, bounded dispatch composition, generic history adapters, and safe status projection for the joined pilot.

- Value: `maintainability`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- The finalized integration architecture.
- The accepted runtime identity and history architecture.
- The accepted References selection and admission architecture.
- The accepted Workflow-owned effectful execution architecture.

#### Outputs

- A Bootstrap host-composition architecture with exact ports, configuration, lifecycle, failure, containment, and status contracts.

#### Changes

- Define reviewed configuration for exact Workflow, SDK, Mothership, and owner compatibility identities.
- Define explicit operator initiation and scoped application-grant inputs without treating UI interaction as owner authority.
- Define opaque staged-document handles and path-free bounded transport.
- Define application history, dispatch, restart, and status ports only where assigned by the runtime architecture.
- Define fail-closed startup and shutdown behavior when any dependency, owner adapter, identity producer, or authority input is unavailable.

#### Acceptance

- Bootstrap ports can be implemented without importing owner SQL, storage, state-classification, or provider logic.
- No browser, Pi, Git, workspace path, credential, PDF byte stream, or live capability enters Workflow semantic records.
- The architecture supports a local synthetic pilot without claiming production readiness.

#### Non-goals

- Create a daemon, queue, generic worker fleet, persistent Bootstrap workflow database, or independent scheduler.
- Authorize network provider execution or non-synthetic documents.

### `implementation-workflow-runtime-foundation` — Implement the Workflow-owned runtime foundation

Implement in projectkoios-workflow only the engine services and ports assigned to Workflow by the accepted identity/history and effectful-execution architecture.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The accepted runtime identity and history architecture.
- The accepted Workflow-owned effectful execution architecture.
- A no-blocking-findings cross-owner architecture review.
- Existing Workflow compiler, binding, lifecycle, outcome, admission, and effectful retained-record validation or re-admission contracts.

#### Outputs

- Workflow-owned engine capabilities required by the joined pilot, with stable public or explicitly experimental boundaries and no owner-domain implementation.

#### Changes

- Create a separate Workflow owner task and fresh clean worktree before mutation.
- Implement only the runtime identity, scheduling, history-port, host-port, crash, restart, and orchestration responsibilities assigned to Workflow by accepted architecture.
- Keep the CPN marking as the sole scheduling truth and reject any second scheduler, queue, fired-transition set, or competing run coordinator.
- Preserve compiler identity semantics, the closed outcome taxonomy, literal automatic-replacement-dispatch predicate, and effectful retained-record pure validation or re-admission behavior.
- Keep owner dispatch, effect authority, domain state classification, reconciliation, cancellation, and provider behavior behind nominal ports.
- Keep `WorkflowPurePlan`, `WorkflowPureExecutor`, and `WorkflowPureReplay` pure-only unless separately reviewed architecture explicitly changes them.

#### Acceptance

- The implementation satisfies the accepted owner architecture and passes Workflow owner tests, lint, type checking, packaging, and retained-record replay checks.
- Every runtime value assigned to Workflow has a deterministic producer and every unassigned value remains an explicit caller or owner input.
- Intent-before-entry, host-port invocation, crash, restart, and pure retained-record revalidation behavior matches the accepted architecture.
- Owner effects remain inaccessible without an explicitly configured host adapter and authority.

#### Non-goals

- Implement Workflow engine semantics in Bootstrap or References.
- Embed References-specific operation, storage, or reconciliation behavior in Workflow.
- Release, deploy, publish, or adopt the engine through this coordination task.

### `implementation-references-selection-admission` — Implement References canonical selection and admission

Implement the smallest References-owned adapter that supplies the canonical provision selection, admits the compiler-emitted binding and exact plan membership, and injects it unchanged into the existing owner host and attempt store.

- Value: `integrity`
- Estimated size: `medium`
- Requirements bindings: `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The accepted References selection and admission architecture.
- The accepted Workflow-owned effectful execution and binding interfaces.
- A no-blocking-findings cross-owner architecture review.
- The merged owner fixture at ecfffa59d67b0c3d390bac4faba106ef43390373.

#### Outputs

- A References-owned canonical selector and admission adapter with conformance tests and unchanged owner semantics.

#### Changes

- Create a separate References owner task and clean worktree before mutation.
- Reuse existing descriptor, manifest, host, persistence, ProvisionSemantics, and backend boundaries.
- Reject synthetic, substituted, stale, or mismatched selection, binding, plan, request, implementation, and source evidence.
- Keep historical synthetic attempts separate and immutable.

#### Acceptance

- Only canonical compiler output reaches the owner adapter boundary selected for later owner prepare and attempt-store injection.
- The existing owner outcome matrix, start-key behavior, authority checks, partial-effect handling, reconciliation, and cancellation code remains unchanged.
- Pre-effect selection, admission, substitution, and non-invoking compatibility tests pass without aliasing identities or entering the synthetic owner effect.
- Host and store tests that can invoke the synthetic effect remain deferred to `testing-references-owner-contracts` after explicit authorization.

#### Non-goals

- Move owner semantics into Bootstrap or Workflow.
- Execute a production provider or migrate existing owner data.

### `implementation-bootstrap-host-composition` — Implement Bootstrap Workflow host composition

Implement the approved Bootstrap application layer that configures and composes Workflow engine services with the References owner adapter while retaining no duplicate engine or owner authority.

- Value: `capability`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- The accepted Bootstrap host-composition architecture.
- The accepted Workflow and References public integration contracts.
- A no-blocking-findings cross-owner architecture review.

#### Outputs

- Bootstrap configuration, application ports, lifecycle management, bounded dispatch composition, generic history adapter where assigned, and safe status projection for the synthetic pilot.

#### Changes

- Add exact dependency and compatibility admission only after separate review of pins and packaging.
- Compose nominal Workflow and owner boundaries without importing private owner implementation modules into Bootstrap semantics.
- Require explicit operator initiation and configured grants before dispatch.
- Fail closed on incompatible revisions, dirty or substituted source evidence, missing identity producers, absent authority, malformed payloads, or correlation mismatch.
- Expose bounded status without raw paths, bytes, credentials, capabilities, or private owner evidence.

#### Acceptance

- Bootstrap starts and stops the local synthetic composition deterministically and leaves no orphan process or unreviewed persistent state.
- No Bootstrap module implements Workflow scheduling, owner state classification, automatic retry, repair, or cancellation semantics.
- The integration remains independently testable without network or private data.

#### Non-goals

- Create a persistent orchestration service, generic queue, or second workflow database.
- Wire browser or Pi actions directly to owner effects without the reviewed application boundary.

### `implementation-assemble-joined-pilot` — Assemble the joined synthetic Reference PDF pilot

Compose the exact reviewed Workflow runtime, References selector and host, and Bootstrap application layer into one local synthetic pilot without authorizing production effect execution.

- Value: `risk-reduction`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The compatible Workflow runtime foundation.
- The References canonical selection and admission adapter.
- The Bootstrap host-composition implementation.
- Explicit authorization for the bounded local synthetic owner-effect execution.

#### Outputs

- One bounded joined pilot using a canonical compiled provision Task, synthetic PDF fixture, durable owner evidence, and safe Bootstrap status projection.

#### Changes

- Use exact reviewed revisions and one canonical Task and method source.
- Persist or register the exact intent before owner entry according to the accepted architecture.
- Exercise host dispatch, owner classification, Workflow validation or admission, retained replay, and Bootstrap projection through public boundaries.
- Keep provider network access, arbitrary documents, repair, redispatch, release, and deployment disabled.

#### Acceptance

- The joined pilot reaches only contractually valid terminal outcomes and never rewrites identities or owner evidence.
- Replay performs no owner invocation.
- Synthetic and substitution cases fail closed before protected effects.
- The pilot can be stopped with clean repository and process state.

#### Non-goals

- Claim production readiness, exactly-once execution, arbitrary References support, or owner cutover.
- Use real credentials, private documents, or provider data.

### `testing-workflow-runtime-contracts` — Verify Workflow runtime contracts

Verify the Workflow-owned engine foundation against its accepted architecture with independent literal expectations and regression evidence.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The Workflow runtime implementation and accepted runtime architecture.
- The accepted Workflow-owned effectful execution architecture.
- The applicable Project Koios Python testing and code policies at the reviewed owner revision.

#### Outputs

- Workflow-owned unit, contract, replay, persistence-port, packaging, and adversarial validation evidence.

#### Changes

- Test deterministic runtime identity behavior assigned to Workflow, collision and recurrence behavior, compiler-binding and plan membership, all closed outcomes, success admission, replacement-dispatch policy, crash and restart boundaries, and effectful retained-record pure validation or re-admission.
- Use literal independent oracles for identities, fields, ordering, bytes, outcomes, and negative partitions rather than implementation-derived expected values.
- Prove owner effects and owner-state classification are inaccessible from Workflow-only tests.
- Keep `WorkflowPureReplay` and the pure-only executor out of effectful tests unless a separately accepted architecture changes their boundary.
- Compare broad validation with the accepted baseline and distinguish new failures from existing debt.

#### Acceptance

- Focused and full Workflow tests, Ruff, formatting, owner-configured service Mypy, strict Mypy for changed and new runtime modules and tests where applicable, strict standalone SDK Mypy, source and wheel builds, isolated install, generated-document, and diff checks pass at exact revisions.
- A service-wide strict-Mypy probe is compared with the accepted baseline and unchanged unrelated diagnostics are reported separately rather than attributed to this slice.
- Tests resolve to the accepted runtime contract and do not claim production or scientific validation.

#### Non-goals

- Use passing round trips or production constants as the sole oracle.
- Exercise live providers or protected owner effects.

### `testing-references-owner-contracts` — Verify References owner contracts

Verify canonical selection and admission plus the unchanged References host semantics with owner-independent literal expectations.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The References selector and admission implementation.
- The accepted Reference PDF pilot architecture and existing ProvisionSemantics contract.
- Explicit authorization for the bounded local synthetic owner-effect execution.

#### Outputs

- References-owned selection, admission, host, persistence, recovery, replay, and substitution evidence.

#### Changes

- Test exact canonical selection fields and compiler-binding admission, plan membership, host and store injection, and synthetic identity rejection.
- Retain independent literal matrix expectations for every owner state and Workflow outcome.
- Test stable start-key collisions, duplicate intent behavior, pre-entry cancellation, response loss, restart, stale ambiguity, query-only reconciliation, and immutable replay.
- Prove no test derives expected outcomes from `ProvisionSemantics` implementation code.

#### Acceptance

- Focused and full References tests, Ruff, formatting, strict Mypy, workspace builds, isolated installation, generated documents, and diff checks pass.
- Owner tests demonstrate unchanged receipt, binding, partial-effect, authority, storage, and reconciliation behavior.

#### Non-goals

- Use production documents, provider credentials, or live services.
- Treat synthetic conformance as production adoption.

### `testing-bootstrap-host-contracts` — Verify Bootstrap host contracts

Verify Bootstrap configuration, containment, lifecycle, authorization interaction, dispatch composition, history adapters, and status projection without retesting owner semantics as Bootstrap behavior.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- The Bootstrap host-composition implementation and accepted architecture.
- Sanitized fake Workflow and owner ports plus exact compatible source evidence.

#### Outputs

- Bootstrap-owned unit, application, process-lifecycle, configuration, containment, and failure evidence.

#### Changes

- Test exact pin admission, configuration bounds, explicit initiation, grant absence, path and capability containment, cancellation of application operations, shutdown, and restart.
- Test fail-closed behavior for malformed or substituted identities, bindings, outcomes, revisions, payloads, and status evidence.
- Assert that Bootstrap stores no duplicate owner attempt journal and implements no scheduler, outcome matrix, retry, repair, or cancellation policy.
- Use temporary repositories and synthetic records with independent expected JSON and status envelopes.

#### Acceptance

- Focused and full Bootstrap Python and TypeScript checks, schemas, generated documents, browser checks where applicable, and staged-snapshot verification pass.
- No test requires a dirty owner checkout, private file, live provider, or ambient session state.

#### Non-goals

- Infer owner correctness from Bootstrap mocks alone.
- Use browser success as proof of Workflow or References semantic correctness.

### `testing-joined-synthetic-pilot` — Verify the joined synthetic pilot

Verify the complete Bootstrap-to-Workflow-to-References composition through real public boundaries and exact revisions without enabling production effects.

- Value: `verification`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The assembled joined synthetic pilot.
- Passing owner-specific Workflow, References, and Bootstrap contract evidence.
- A no-blocking-findings joined implementation review.
- Explicit authorization for the bounded local synthetic owner-effect execution.

#### Outputs

- Cross-repository conformance, crash, restart, replay, substitution, and no-protected-effect evidence for the first joined pilot.

#### Changes

- Compile the canonical provision source and prove the admitted binding is the exact plan member used by owner prepare.
- Cover success, pre-entry rejection, known non-application, partial application, ambiguity, retained replay, crash-before-entry, possible-entry response loss, restart, and stable-key collision.
- Prove validation or success admission precedes owner outcome append and replay invokes no owner effect.
- Reject synthetic identities, alternate plans, occurrences, attempts, manifests, revisions, staged targets, and request digests with literal expected failures.
- Capture exact source commits, trees, package artifacts, commands, and clean-worktree evidence.

#### Acceptance

- The joined suite passes against exact reviewed revisions with no network, credentials, private data, or provider execution.
- Independent evidence distinguishes library behavior, owner behavior, application composition, and operator authorization.
- Literal assertions prove that `SUCCEEDED`, `FAILED_AFTER_APPLY`, and `AMBIGUOUS` block automatic replacement dispatch, while `REJECTED_BEFORE_EFFECT` and `KNOWN_NOT_APPLIED` do not block the generic predicate and do not authorize another attempt.
- The pilot disables every subsequent attempt after any retained result unless a separate References policy and explicit operator authorization permit one.

#### Non-goals

- Claim deployed behavior, real-provider readiness, global exactly-once guarantees, or production recovery.
- Hide missing owner evidence behind retries or test-only aliases.

### `review-cross-owner-architecture` — Review cross-owner architecture

Obtain independent Workflow, References, and Bootstrap reviews of ownership, runtime identity, persistence, authority, replay, and operational gates before implementation is accepted.

- Value: `reviewability`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- All architecture outputs for the engine-adoption slice.

#### Outputs

- A no-blocking-findings cross-owner architecture review.

#### Changes

- Require each owner to review only its authority and public integration surface.
- Resolve every MUST_FIX ownership or contract mismatch before implementation acceptance.
- Keep technical review separate from effect, release, deployment, or publication authorization.

#### Acceptance

- No unresolved ownership ambiguity, nonexistent contract field, duplicate authority, or false evidence claim remains.
- The architecture remains parent-first and generated documents are current.

#### Non-goals

- Use operator approval as a substitute for technical owner review.
- Authorize implementation in another repository through a Bootstrap review.

### `review-implementation-boundaries` — Review pre-effect implementation boundaries

Independently verify the Workflow, References, and Bootstrap owner implementations before any local synthetic owner effect is invoked or joined pilot is assembled.

- Value: `reviewability`
- Estimated size: `large`
- Requirements bindings: `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- The Workflow, References, and Bootstrap owner-specific implementation diffs and validation evidence.
- The accepted architecture and exact dependency revisions.

#### Outputs

- A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices.

#### Changes

- Review public API use, private imports, dependency direction, persistence authority, identity production, host ports, cancellation, and shutdown behavior in the three owner-specific implementations.
- Use adversarial review for aliasing, substitution, retry, capability leakage, path leakage, duplicate storage, and confused-deputy risks.
- Require clean diffs and preserved unrelated work in every owner repository.
- Do not assemble or invoke the joined synthetic effect during this pre-effect review.

#### Acceptance

- All blocking owner-specific implementation findings are resolved before local synthetic authorization.
- No Bootstrap code owns Workflow scheduling or References state semantics.
- No Workflow code embeds References behavior and no References code weakens compiler identity checks.

#### Non-goals

- Merge, release, deploy, or publish as part of code review.
- Treat package installation alone as integration correctness.

### `testing-joined-pre-effect-conformance` — Verify joined pre-effect conformance

Verify the canonical compiled plan, reviewed runtime identities, real References prepare boundary, isolated attempt retention, substitution rejection, and retained-evidence replay before requesting authorization to enter the synthetic owner effect.

- Value: `risk-reduction`
- Estimated size: `large`
- Requirements bindings: `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims), `compiler-owner-acceptance-route` (Merged owner evidence and compiler/runtime continuity route)

#### Inputs

- The compatible Workflow runtime foundation.
- The References canonical selection and admission adapter.
- The Bootstrap host-composition implementation.
- A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices.
- Exact compatible source revisions or artifacts and the reviewed runtime identity producer.

#### Outputs

- Joined pre-effect conformance evidence proving canonical prepare, retention, substitution rejection, and replay without owner effect entry.

#### Changes

- Compile the canonical provision Task and method with the owner-approved selection and retrieve the exact compiler-emitted binding from the admitted plan closure.
- Supply occurrence and attempt values only through the reviewed runtime producer and inject the unchanged binding and identities into the real `ReferenceDocumentProvisionHost` and an isolated owner attempt store.
- Call `prepare` and verify exact intent registration without calling `start`, entering `ProvideReferencePdf.provide`, receiving a PDF, or creating collection or citekey bindings.
- Exercise task, method, selection, binding, plan, transition, occurrence, attempt, descriptor, manifest, implementation, request, staged-target, and source substitution rejection through public boundaries.
- Retain an allowed `REJECTED_BEFORE_EFFECT` or `KNOWN_NOT_APPLIED` result where required by the reviewed host contract; prove owner/application loading and Workflow pure revalidation, and assert that success admission rejects the retained non-success without owner invocation or a canonical applied-outcome claim.
- Record exact revisions, trees, artifacts, commands, path-free fixtures, journal evidence, cleanup, and clean-worktree status.

#### Acceptance

- The exact canonical plan member reaches owner `prepare` unchanged and the isolated owner journal contains the exact correlated intent and permitted pre-entry evidence.
- No owner effect entry, PDF receipt, collection membership mutation, citekey binding, provider access, or effectful terminal success occurs.
- Every substitution fails closed before owner effect entry.
- Retained non-success evidence passes pure revalidation, is rejected by success admission, invokes no owner effect, and does not claim an applied canonical result.
- This evidence is reviewed before any local synthetic effect authorization request.

#### Non-goals

- Call `start`, invoke `ProvideReferencePdf.provide`, receive or bind a PDF, or exercise applied outcomes.
- Treat disposable owner-journal preparation as production adoption or effect authorization.

### `review-authorize-local-synthetic-effect-execution` — Authorize local synthetic effect execution

Present the no-blocking architecture and pre-effect implementation evidence for a prospective operator decision before any joined or owner test invokes the synthetic References effect.

- Value: `governance`
- Estimated size: `small`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- A no-blocking-findings cross-owner architecture review.
- A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices.
- Joined pre-effect conformance evidence proving canonical prepare, retention, substitution rejection, and replay without owner effect entry.
- The exact synthetic operation, fixture, worktrees, commands, state effects, cleanup, stop conditions, and recovery limits.

#### Outputs

- Explicit authorization for the bounded local synthetic owner-effect execution.

#### Changes

- Describe the exact `%PDF-` synthetic input, local owner store, expected receipt and binding state, and permitted terminal outcomes.
- Identify every command that can invoke the owner host, the repository and external state it may change, and the deterministic cleanup or preservation plan.
- Separate this local synthetic authorization from real-document use, provider access, release, deployment, publication, and production adoption.

#### Acceptance

- No joined assembly or owner test invokes the synthetic effect before an explicit authorization naming that operation and scope.
- A deferral produces no authorization output and leaves all effect-invoking tasks blocked without weakening tests or substituting mocks for the required later evidence.

#### Non-goals

- Authorize real documents, live providers, credentials, production storage, release, deployment, or publication.
- Convert technical review into operator authorization.

### `review-joined-implementation-boundary` — Review the joined implementation boundary

Independently review the assembled local pilot after authorized synthetic assembly and before joined effect-running verification.

- Value: `reviewability`
- Estimated size: `medium`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `repository-ownership-map` (Workflow, References, and Bootstrap repository ownership), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- The assembled joined synthetic pilot.
- The accepted architecture and owner-specific implementation reviews.

#### Outputs

- A no-blocking-findings joined implementation review.

#### Changes

- Review exact source and artifact identities, dependency direction, runtime identity flow, plan membership, host dispatch, intent-before-entry ordering, outcome validation-before-append, retained loading, and clean shutdown.
- Verify that the joined code composes public or explicitly reviewed experimental boundaries and does not duplicate owner or engine semantics.
- Apply adversarial review for substitution, aliasing, duplicate dispatch, unauthorized later attempts, capability leakage, stale evidence, and confused-deputy behavior.

#### Acceptance

- Every joined runtime value and persisted record has one source and one authority.
- No blocking cross-repository implementation finding remains before joined verification.
- Owner-routed corrections keep this review incomplete until a repeated review produces the no-blocking output.
- The review does not claim production readiness or authorize another protected operation.

#### Non-goals

- Run additional owner effects during review.
- Merge, release, deploy, publish, or adopt the pilot.

### `review-test-evidence` — Review test evidence

Review owner-specific and joined tests against the accepted contracts and Project Koios test policy, including independent oracles, negative partitions, baseline comparisons, and evidence limitations.

- Value: `reviewability`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- All changed tests, fixtures, declarations, commands, and validation reports.
- The accepted architecture and owner test policies at exact revisions.

#### Outputs

- A policy-aware test review distinguishing verified behavior, weak or missing evidence, unchanged debt, and unproved production claims.

#### Changes

- Map every changed test to one owning requirement and public boundary.
- Reject implementation-derived oracles, broad mocks in place of public integration, hidden skips, and success-only coverage.
- Compare broad failures to accepted baselines under comparable toolchains.
- Separate software verification, owner-domain validation, operator acceptance, and production authorization.

#### Acceptance

- Every accepted evidence claim has a governing contract, owner, independent oracle, exact command, and bounded limitation.
- No passing suite is reported as production readiness or effect authorization.

#### Non-goals

- Rewrite tests during read-only review without authorization.
- Ask the operator to certify technical test adequacy.

### `review-authorize-effect-adoption` — Gate effect execution and adoption

Present the reviewed architecture, implementation, and test evidence for a separate operator decision on the next exact effect-execution or adoption step.

- Value: `governance`
- Estimated size: `small`
- Requirements bindings: `bootstrap-agent-boundary` (Bootstrap ownership, protected-operation, and cross-repository mutation boundaries), `workflow-integration-architecture` (Parent application-composition and Workflow ownership contract), `reference-pilot-architecture` (Reference PDF provision pilot composition, prerequisites, and nonclaims)

#### Inputs

- No-blocking-findings architecture, pre-effect implementation, joined implementation, and test reviews.
- Exact artifact, revision, environment, operation, authority, rollback, and stop-condition evidence.

#### Outputs

- One explicit operator request for a bounded next operation or a recorded decision to defer adoption.

#### Changes

- State the exact synthetic or real operation proposed, affected owner state, credentials or provider access, reversibility, monitoring, stop conditions, and recovery limits.
- Keep local synthetic execution, owner effect execution, production deployment, release, publication, and catalog adoption as separate authorizations.
- Do not infer authorization from technical review, merged code, configured credentials, or an available UI action.

#### Acceptance

- The operator can approve or reject one concrete protected operation without assuming technical-review responsibility.
- No effect executes and no artifact is released, deployed, or published before that explicit authorization.

#### Non-goals

- Bundle multiple protected operations into one vague approval.
- Treat the task record as effect authority.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `deliver-bootstrap-workflow-engine-adoption` | `architecture-finalize-integration-boundary` | Establishes the reviewed parent and pilot architecture that governs all later work. |
| `deliver-bootstrap-workflow-engine-adoption` | `architecture-assign-runtime-identity-history` | Closes the missing occurrence, attempt, generic-history, loading, and restart ownership contract. |
| `deliver-bootstrap-workflow-engine-adoption` | `architecture-define-workflow-effectful-execution` | Defines the Workflow-owned effectful engine boundary before any engine implementation. |
| `deliver-bootstrap-workflow-engine-adoption` | `architecture-define-owner-selection-admission` | Defines the References-owned canonical selection and compiler-binding admission seam. |
| `deliver-bootstrap-workflow-engine-adoption` | `architecture-define-bootstrap-host-composition` | Defines Bootstrap application ports, configuration, lifecycle, and status responsibilities. |
| `deliver-bootstrap-workflow-engine-adoption` | `implementation-workflow-runtime-foundation` | Builds only the Workflow-owned engine capabilities assigned by accepted architecture. |
| `deliver-bootstrap-workflow-engine-adoption` | `implementation-references-selection-admission` | Builds only the References-owned canonical adapter while preserving owner semantics. |
| `deliver-bootstrap-workflow-engine-adoption` | `implementation-bootstrap-host-composition` | Builds Bootstrap application composition without duplicating engine or owner authority. |
| `deliver-bootstrap-workflow-engine-adoption` | `implementation-assemble-joined-pilot` | Combines the reviewed owner implementations after prospective synthetic-effect authorization. |
| `deliver-bootstrap-workflow-engine-adoption` | `testing-workflow-runtime-contracts` | Provides Workflow-owner contract and regression evidence. |
| `deliver-bootstrap-workflow-engine-adoption` | `testing-references-owner-contracts` | Provides References-owner selection, host, persistence, and recovery evidence after authorization. |
| `deliver-bootstrap-workflow-engine-adoption` | `testing-bootstrap-host-contracts` | Provides Bootstrap configuration, containment, lifecycle, and projection evidence. |
| `deliver-bootstrap-workflow-engine-adoption` | `testing-joined-synthetic-pilot` | Provides authorized real-boundary cross-repository conformance evidence. |
| `deliver-bootstrap-workflow-engine-adoption` | `review-cross-owner-architecture` | Closes cross-owner architecture before implementation begins. |
| `deliver-bootstrap-workflow-engine-adoption` | `review-implementation-boundaries` | Closes owner-specific implementation review before synthetic effects. |
| `deliver-bootstrap-workflow-engine-adoption` | `review-authorize-local-synthetic-effect-execution` | Provides the prospective gate for any local synthetic owner effect. |
| `deliver-bootstrap-workflow-engine-adoption` | `review-joined-implementation-boundary` | Reviews the assembled joined boundary before joined verification. |
| `deliver-bootstrap-workflow-engine-adoption` | `review-test-evidence` | Reviews oracle independence, policy conformance, regressions, and evidence limits. |
| `deliver-bootstrap-workflow-engine-adoption` | `review-authorize-effect-adoption` | Separates verified synthetic evidence from later real effect or adoption decisions. |
| `deliver-bootstrap-workflow-engine-adoption` | `testing-joined-pre-effect-conformance` | Proves canonical joined prepare, retention, substitution rejection, and replay without entering the owner effect before authorization. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `architecture-finalize-integration-boundary` | Reviewed parent and pilot architecture documents with exact ownership, evidence, sequence, nonclaims, and operational gates. | `architecture-assign-runtime-identity-history` | The finalized Workflow integration architecture. | Runtime identity and history ownership extends the reviewed parent boundary. |
| `architecture-finalize-integration-boundary` | Reviewed parent and pilot architecture documents with exact ownership, evidence, sequence, nonclaims, and operational gates. | `architecture-define-owner-selection-admission` | The finalized integration architecture. | Owner selection and admission preserves the parent and pilot ownership rules. |
| `architecture-finalize-integration-boundary` | Reviewed parent and pilot architecture documents with exact ownership, evidence, sequence, nonclaims, and operational gates. | `architecture-define-workflow-effectful-execution` | The finalized Workflow integration architecture. | Workflow effectful execution architecture begins from the accepted cross-owner boundary. |
| `architecture-assign-runtime-identity-history` | A reviewed runtime contract assigning every identity-production, generic-history, loading, and restart responsibility to one owner. | `architecture-define-workflow-effectful-execution` | The accepted runtime identity and history architecture. | The engine architecture cannot preassign runtime identity or history ownership. |
| `architecture-assign-runtime-identity-history` | A reviewed runtime contract assigning every identity-production, generic-history, loading, and restart responsibility to one owner. | `architecture-define-bootstrap-host-composition` | The accepted runtime identity and history architecture. | Bootstrap host ports need the assigned runtime and history boundary. |
| `architecture-define-owner-selection-admission` | A References-owned selection and post-compile admission architecture ready for an owner implementation task. | `architecture-define-bootstrap-host-composition` | The accepted References selection and admission architecture. | Bootstrap composition needs the exact owner adapter contract. |
| `architecture-define-workflow-effectful-execution` | A Workflow-owned effectful execution architecture defining scheduler authority, runtime services, ports, crash behavior, replay semantics, and exclusions. | `architecture-define-bootstrap-host-composition` | The accepted Workflow-owned effectful execution architecture. | Bootstrap composition needs the reviewed engine host interface. |
| `architecture-finalize-integration-boundary` | Reviewed parent and pilot architecture documents with exact ownership, evidence, sequence, nonclaims, and operational gates. | `review-cross-owner-architecture` | All architecture outputs for the engine-adoption slice. | Cross-owner review must close the complete architecture set before implementation. |
| `architecture-assign-runtime-identity-history` | A reviewed runtime contract assigning every identity-production, generic-history, loading, and restart responsibility to one owner. | `review-cross-owner-architecture` | All architecture outputs for the engine-adoption slice. | Cross-owner review must close the complete architecture set before implementation. |
| `architecture-define-workflow-effectful-execution` | A Workflow-owned effectful execution architecture defining scheduler authority, runtime services, ports, crash behavior, replay semantics, and exclusions. | `review-cross-owner-architecture` | All architecture outputs for the engine-adoption slice. | Cross-owner review must close the complete architecture set before implementation. |
| `architecture-define-owner-selection-admission` | A References-owned selection and post-compile admission architecture ready for an owner implementation task. | `review-cross-owner-architecture` | All architecture outputs for the engine-adoption slice. | Cross-owner review must close the complete architecture set before implementation. |
| `architecture-define-bootstrap-host-composition` | A Bootstrap host-composition architecture with exact ports, configuration, lifecycle, failure, containment, and status contracts. | `review-cross-owner-architecture` | All architecture outputs for the engine-adoption slice. | Cross-owner review must close the complete architecture set before implementation. |
| `review-cross-owner-architecture` | A no-blocking-findings cross-owner architecture review. | `implementation-workflow-runtime-foundation` | A no-blocking-findings cross-owner architecture review. | No owner implementation begins before architecture review closes. |
| `review-cross-owner-architecture` | A no-blocking-findings cross-owner architecture review. | `implementation-references-selection-admission` | A no-blocking-findings cross-owner architecture review. | No owner implementation begins before architecture review closes. |
| `review-cross-owner-architecture` | A no-blocking-findings cross-owner architecture review. | `implementation-bootstrap-host-composition` | A no-blocking-findings cross-owner architecture review. | No owner implementation begins before architecture review closes. |
| `architecture-assign-runtime-identity-history` | A reviewed runtime contract assigning every identity-production, generic-history, loading, and restart responsibility to one owner. | `implementation-workflow-runtime-foundation` | The accepted runtime identity and history architecture. | Workflow implementation follows assigned ownership. |
| `architecture-define-workflow-effectful-execution` | A Workflow-owned effectful execution architecture defining scheduler authority, runtime services, ports, crash behavior, replay semantics, and exclusions. | `implementation-workflow-runtime-foundation` | The accepted Workflow-owned effectful execution architecture. | Workflow implementation follows its owner architecture. |
| `architecture-define-owner-selection-admission` | A References-owned selection and post-compile admission architecture ready for an owner implementation task. | `implementation-references-selection-admission` | The accepted References selection and admission architecture. | References implementation follows its owner architecture. |
| `architecture-define-workflow-effectful-execution` | A Workflow-owned effectful execution architecture defining scheduler authority, runtime services, ports, crash behavior, replay semantics, and exclusions. | `implementation-references-selection-admission` | The accepted Workflow-owned effectful execution and binding interfaces. | References can implement in parallel against reviewed Workflow interfaces. |
| `architecture-define-bootstrap-host-composition` | A Bootstrap host-composition architecture with exact ports, configuration, lifecycle, failure, containment, and status contracts. | `implementation-bootstrap-host-composition` | The accepted Bootstrap host-composition architecture. | Bootstrap implementation follows its owner architecture. |
| `architecture-define-workflow-effectful-execution` | A Workflow-owned effectful execution architecture defining scheduler authority, runtime services, ports, crash behavior, replay semantics, and exclusions. | `implementation-bootstrap-host-composition` | The accepted Workflow and References public integration contracts. | Bootstrap composes reviewed interfaces rather than waiting for concrete artifacts. |
| `architecture-define-owner-selection-admission` | A References-owned selection and post-compile admission architecture ready for an owner implementation task. | `implementation-bootstrap-host-composition` | The accepted Workflow and References public integration contracts. | Bootstrap composes reviewed interfaces rather than private owner code. |
| `implementation-workflow-runtime-foundation` | Workflow-owned engine capabilities required by the joined pilot, with stable public or explicitly experimental boundaries and no owner-domain implementation. | `review-implementation-boundaries` | The Workflow, References, and Bootstrap owner-specific implementation diffs and validation evidence. | Owner-specific code is reviewed before any synthetic effect. |
| `implementation-references-selection-admission` | A References-owned canonical selector and admission adapter with conformance tests and unchanged owner semantics. | `review-implementation-boundaries` | The Workflow, References, and Bootstrap owner-specific implementation diffs and validation evidence. | Owner-specific code is reviewed before any synthetic effect. |
| `implementation-bootstrap-host-composition` | Bootstrap configuration, application ports, lifecycle management, bounded dispatch composition, generic history adapter where assigned, and safe status projection for the synthetic pilot. | `review-implementation-boundaries` | The Workflow, References, and Bootstrap owner-specific implementation diffs and validation evidence. | Owner-specific code is reviewed before any synthetic effect. |
| `review-cross-owner-architecture` | A no-blocking-findings cross-owner architecture review. | `review-authorize-local-synthetic-effect-execution` | A no-blocking-findings cross-owner architecture review. | Synthetic effects need closed architecture review. |
| `review-implementation-boundaries` | A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices. | `review-authorize-local-synthetic-effect-execution` | A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices. | Synthetic effects need closed pre-effect implementation review. |
| `implementation-workflow-runtime-foundation` | Workflow-owned engine capabilities required by the joined pilot, with stable public or explicitly experimental boundaries and no owner-domain implementation. | `implementation-assemble-joined-pilot` | The compatible Workflow runtime foundation. | The joined pilot needs the exact Workflow runtime. |
| `implementation-references-selection-admission` | A References-owned canonical selector and admission adapter with conformance tests and unchanged owner semantics. | `implementation-assemble-joined-pilot` | The References canonical selection and admission adapter. | The joined pilot needs canonical owner admission. |
| `implementation-bootstrap-host-composition` | Bootstrap configuration, application ports, lifecycle management, bounded dispatch composition, generic history adapter where assigned, and safe status projection for the synthetic pilot. | `implementation-assemble-joined-pilot` | The Bootstrap host-composition implementation. | The joined pilot needs the application composition boundary. |
| `review-authorize-local-synthetic-effect-execution` | Explicit authorization for the bounded local synthetic owner-effect execution. | `implementation-assemble-joined-pilot` | Explicit authorization for the bounded local synthetic owner-effect execution. | Assembly that dispatches the synthetic owner effect requires prospective authorization. |
| `implementation-workflow-runtime-foundation` | Workflow-owned engine capabilities required by the joined pilot, with stable public or explicitly experimental boundaries and no owner-domain implementation. | `testing-workflow-runtime-contracts` | The Workflow runtime implementation and accepted runtime architecture. | Workflow tests exercise the exact owner implementation. |
| `architecture-define-workflow-effectful-execution` | A Workflow-owned effectful execution architecture defining scheduler authority, runtime services, ports, crash behavior, replay semantics, and exclusions. | `testing-workflow-runtime-contracts` | The accepted Workflow-owned effectful execution architecture. | Workflow tests must map to the owner architecture. |
| `implementation-references-selection-admission` | A References-owned canonical selector and admission adapter with conformance tests and unchanged owner semantics. | `testing-references-owner-contracts` | The References selector and admission implementation. | References tests exercise the exact owner implementation. |
| `review-authorize-local-synthetic-effect-execution` | Explicit authorization for the bounded local synthetic owner-effect execution. | `testing-references-owner-contracts` | Explicit authorization for the bounded local synthetic owner-effect execution. | Owner tests that invoke the synthetic effect require prospective authorization. |
| `implementation-bootstrap-host-composition` | Bootstrap configuration, application ports, lifecycle management, bounded dispatch composition, generic history adapter where assigned, and safe status projection for the synthetic pilot. | `testing-bootstrap-host-contracts` | The Bootstrap host-composition implementation and accepted architecture. | Bootstrap tests exercise the exact application implementation. |
| `implementation-assemble-joined-pilot` | One bounded joined pilot using a canonical compiled provision Task, synthetic PDF fixture, durable owner evidence, and safe Bootstrap status projection. | `review-joined-implementation-boundary` | The assembled joined synthetic pilot. | The joined code boundary is reviewed before joined verification. |
| `review-implementation-boundaries` | A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices. | `review-joined-implementation-boundary` | The accepted architecture and owner-specific implementation reviews. | Joined review builds on closed owner-specific implementation review. |
| `implementation-assemble-joined-pilot` | One bounded joined pilot using a canonical compiled provision Task, synthetic PDF fixture, durable owner evidence, and safe Bootstrap status projection. | `testing-joined-synthetic-pilot` | The assembled joined synthetic pilot. | Joined tests require the assembled pilot. |
| `review-joined-implementation-boundary` | A no-blocking-findings joined implementation review. | `testing-joined-synthetic-pilot` | A no-blocking-findings joined implementation review. | Joined tests begin only after blocking joined code findings are resolved. |
| `review-authorize-local-synthetic-effect-execution` | Explicit authorization for the bounded local synthetic owner-effect execution. | `testing-joined-synthetic-pilot` | Explicit authorization for the bounded local synthetic owner-effect execution. | Joined effect-running tests require prospective authorization. |
| `testing-workflow-runtime-contracts` | Workflow-owned unit, contract, replay, persistence-port, packaging, and adversarial validation evidence. | `testing-joined-synthetic-pilot` | Passing owner-specific Workflow, References, and Bootstrap contract evidence. | Joined evidence starts from a verified engine boundary. |
| `testing-references-owner-contracts` | References-owned selection, admission, host, persistence, recovery, replay, and substitution evidence. | `testing-joined-synthetic-pilot` | Passing owner-specific Workflow, References, and Bootstrap contract evidence. | Joined evidence starts from a verified owner boundary. |
| `testing-bootstrap-host-contracts` | Bootstrap-owned unit, application, process-lifecycle, configuration, containment, and failure evidence. | `testing-joined-synthetic-pilot` | Passing owner-specific Workflow, References, and Bootstrap contract evidence. | Joined evidence starts from a verified application boundary. |
| `testing-workflow-runtime-contracts` | Workflow-owned unit, contract, replay, persistence-port, packaging, and adversarial validation evidence. | `review-test-evidence` | All changed tests, fixtures, declarations, commands, and validation reports. | Each evidence class must be reviewed against its owner contract and policy. |
| `testing-references-owner-contracts` | References-owned selection, admission, host, persistence, recovery, replay, and substitution evidence. | `review-test-evidence` | All changed tests, fixtures, declarations, commands, and validation reports. | Each evidence class must be reviewed against its owner contract and policy. |
| `testing-bootstrap-host-contracts` | Bootstrap-owned unit, application, process-lifecycle, configuration, containment, and failure evidence. | `review-test-evidence` | All changed tests, fixtures, declarations, commands, and validation reports. | Each evidence class must be reviewed against its owner contract and policy. |
| `testing-joined-synthetic-pilot` | Cross-repository conformance, crash, restart, replay, substitution, and no-protected-effect evidence for the first joined pilot. | `review-test-evidence` | All changed tests, fixtures, declarations, commands, and validation reports. | Each evidence class must be reviewed against its owner contract and policy. |
| `review-cross-owner-architecture` | A no-blocking-findings cross-owner architecture review. | `review-authorize-effect-adoption` | No-blocking-findings architecture, pre-effect implementation, joined implementation, and test reviews. | Later protected adoption requires closed architecture review. |
| `review-implementation-boundaries` | A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices. | `review-authorize-effect-adoption` | No-blocking-findings architecture, pre-effect implementation, joined implementation, and test reviews. | Later protected adoption requires closed owner-specific implementation review. |
| `review-joined-implementation-boundary` | A no-blocking-findings joined implementation review. | `review-authorize-effect-adoption` | No-blocking-findings architecture, pre-effect implementation, joined implementation, and test reviews. | Later protected adoption requires closed joined implementation review. |
| `review-test-evidence` | A policy-aware test review distinguishing verified behavior, weak or missing evidence, unchanged debt, and unproved production claims. | `review-authorize-effect-adoption` | No-blocking-findings architecture, pre-effect implementation, joined implementation, and test reviews. | Later protected adoption requires reviewed evidence and limitations. |
| `implementation-workflow-runtime-foundation` | Workflow-owned engine capabilities required by the joined pilot, with stable public or explicitly experimental boundaries and no owner-domain implementation. | `testing-joined-pre-effect-conformance` | The compatible Workflow runtime foundation. | Pre-effect joined conformance needs the exact Workflow runtime artifact. |
| `implementation-references-selection-admission` | A References-owned canonical selector and admission adapter with conformance tests and unchanged owner semantics. | `testing-joined-pre-effect-conformance` | The References canonical selection and admission adapter. | Pre-effect joined conformance needs the real owner selector and host boundary. |
| `implementation-bootstrap-host-composition` | Bootstrap configuration, application ports, lifecycle management, bounded dispatch composition, generic history adapter where assigned, and safe status projection for the synthetic pilot. | `testing-joined-pre-effect-conformance` | The Bootstrap host-composition implementation. | Pre-effect joined conformance needs the reviewed application composition. |
| `review-implementation-boundaries` | A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices. | `testing-joined-pre-effect-conformance` | A no-blocking-findings pre-effect implementation review for Workflow, References, and Bootstrap owner slices. | Joined prepare evidence starts only after owner implementations pass pre-effect review. |
| `testing-joined-pre-effect-conformance` | Joined pre-effect conformance evidence proving canonical prepare, retention, substitution rejection, and replay without owner effect entry. | `review-authorize-local-synthetic-effect-execution` | Joined pre-effect conformance evidence proving canonical prepare, retention, substitution rejection, and replay without owner effect entry. | Prospective synthetic-effect authorization requires joined canonical prepare and replay evidence without effect entry. |
