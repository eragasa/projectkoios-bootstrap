<!-- Generated from specs/json/architecture/src/python/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json. -->

# Workflow external-effect adapter contract

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/src/python/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json`](../../../../../../../../../specs/json/architecture/src/python/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/src/python/projectkoios/bootstrap/integrations/workflow/external-effect-contract/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.python.integrations.workflow.external-effect-contract`
- Architecture version: `0.1.0`
- Status: **Draft**
- Source SHA-256: `122d93b5f289043ebc0ca2fef67eb017548b53e3ccc98f35321262e24baeb31d`

## Scope and revision identity

This Bootstrap-owned slice is architecture and contract-test evidence only. It verifies a deterministic fake Bootstrap external-effect adapter against the Workflow development-run contract merged as 46c1796ef6ecc7b186018bcfeb347a6dff981914. Because that merge object is not present in the authorized local checkout, read-only verification uses parent revision 9eb117dea3595a106e14673306b049bac82a18e5 and requires exact tree 9a10fce553c365f1e8e9323f6521afa341f98aa2, which is the verified content identity of the merged revision. The verifier does not fetch, move refs, modify Workflow, or accept another tree.

The contract consumes Workflow's nominal DevelopmentEffectPort, DevelopmentEffectRequest, DevelopmentEffectResult, DevelopmentRunCoordinator, runtime repository, and restricted development CPN implementation from that exact source tree. Bootstrap does not copy their durable state model, route validation, marking semantics, replay policy, or result-admission rules.

## Fake Bootstrap effect boundary

- The contract adapter subclasses Workflow's nominal DevelopmentEffectPort and implements only observe and dispatch.
- A disposable in-memory fake facility retains primitive deterministic observations by exact Workflow request identity and an exact ordered observe/dispatch call trace. Dispatch fails if that identity is already observed, so the contract cannot mask a repeated dispatch call. The facility models external evidence for tests; it is not a Workflow repository, marking, event chain, run aggregate, checkpoint, queue, or Bootstrap persistence authority.
- Every coordinator operation is reconstructed over Workflow's own temporary SQLite runtime repository, while the fake adapter is reconstructed around the same fake facility observation boundary. Workflow alone retains run state, requests, results, firings, revisions, restart state, and replay evidence.
- The accepted route observes two implementation results and two technical-review results and stops at Workflow's human-decision-required outcome without admitting, inferring, or storing a human decision.

## Restart, replay, uncertainty, and cancellation

- Restart evidence reconstructs a fresh Workflow coordinator, runtime repository adapter, CPN engine, and Bootstrap fake adapter for each boundary operation. No Bootstrap run snapshot is used.
- Replay uses an adapter that rejects every observation and dispatch call. Exact replay reaches the retained Workflow state with zero Bootstrap effect access.
- An injected Workflow result-retention conflict after fake external completion returns an uncertain operation result. The asserted call trace is exactly observe, dispatch, observe for the same request identity; a fresh coordinator retains the observed completion without a second dispatch call.
- The pinned Workflow slice exposes no cancellation operation on DevelopmentEffectPort or DevelopmentRunCoordinator. The contract asserts that exclusion and does not invent cancellation behavior, cancellation state, or cancellation authority in Bootstrap.

## No-go boundary

This slice adds no production Workflow dependency, service startup, SNAKES adoption, runtime dispatch registration, Git mutation, Pi session, task-status mutation, adapter-dispatched shell or network effect, protected-operation authority, human-decision admission, release, or deployment. The cohesive verifier strips ambient Git, Python, and pytest controls; disables plugin autoload and pytest caching; overrides configured addopts; requires a JUnit report containing the exact four owned tests; redirects bytecode caches to a disposable path outside both repositories; sets GIT_OPTIONAL_LOCKS=0; and rechecks exact Workflow commit, tree, and cleanliness after execution. It performs no fetch or external effect. The slice does not make Bootstrap a workflow engine or state store. Concrete repository, worktree, task, Git, Pi, browser, and repository-workspace resolution remain Bootstrap-owned; Workflow definitions, markings, occurrences, effects, retained results, restart, replay, reconciliation, cancellation policy, and completion remain Workflow-owned.

## Source and verification mapping

- `python/src/projectkoios/bootstrap/integrations/workflow/contract_command.py`
- `python/contract_tests/workflow/test__workflow_external_effect_adapter_contract.py`
- `python/tests/projectkoios/bootstrap/integrations/workflow/test__WorkflowExternalEffectContractVerifier.py`
- `python/contract_tests/workflow/fixtures/external_effect_contract.json`
- `scripts/verify-workflow-external-effect-contract`
- Workflow source: `projectkoios.workflow.runtime.development` at local revision `9eb117dea3595a106e14673306b049bac82a18e5`, tree `9a10fce553c365f1e8e9323f6521afa341f98aa2`, representing merged revision `46c1796ef6ecc7b186018bcfeb347a6dff981914`.
