<!-- Generated from specs/json/architecture/_system/repository-workspace-context/index.json. -->

# Repository-workspace application boundary

> **GENERATED MARKDOWN.**
> [`specs/json/architecture/_system/repository-workspace-context/index.json`](../../../../specs/json/architecture/_system/repository-workspace-context/index.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Architecture --source specs/json/architecture/_system/repository-workspace-context/index.json --write`; do not edit it independently.

- Architecture ID: `projectkoios.bootstrap.architecture.repository-workspace-context`
- Architecture version: `0.1.2`
- Status: **Draft**
- Source SHA-256: `9eff15eed81a16dd8006a6bf9ad4274904eb1357835499702525f8ec837cc42c`

## Ownership and implementation status

The repository-workspace context belongs to Project Koios Bootstrap because it composes one control-console application around a server-configured Git worktree, authoritative task-document location, bounded Git scope, Pi SDK session scope, and path-free browser identity. It is application and deployment context rather than reusable Task semantics or workflow execution semantics. The current bounded implementation is mapped by the Python repository-workspace source architecture and remains subject to the acceptance evidence below.

The Project Koios mothership continues to own generic Repository and RepositoryWorktree values plus the complete projectkoios.tasks semantic family. Bootstrap selects and validates one concrete worktree and derives application scopes from reviewed server configuration without redefining either reusable family.

## Resolved application scope

- A stable configured opaque workspace identifier and display label identify the application context without encoding a server path.
- One canonical existing Git worktree supplies repository identity, Git containment, agent cwd, and the initial Git-backed shared persistent scope.
- The Tasks document-family configuration supplies contained canonical source, schema, and generated-output roots while projectkoios.tasks retains semantic authority.
- The official Pi agent-directory configuration supplies the canonical Pi agent and session roots; Pi SessionManager and native JSONL remain the only durable conversation authority.
- All task, Git, repository-tool, HTTP, and Pi-peer application services receive the resolved context explicitly rather than accepting roots from browser requests. The managed FastAPI child independently revalidates the exact workspace payload before listening, supplies task and Git scope directly to Python application services, and transfers only peer-required private scope to the lifecycle-bound TypeScript child.
- The initial shared-space scope creates no directory, database, mount service, or alternate persistence authority.

## Browser and resolver boundary

Browser transport exposes only a bounded workspace identity containing the opaque identifier and display label. Repository roots, worktree paths, Git directories, task roots, Pi agent or session directories, shared-space paths, credentials, and tool implementations remain server-side. Repository-relative reviewed source paths may remain visible as Git document identities; absolute server paths may not.

A nominal resolver boundary initially returns the one configured workspace and accepts no browser workspace identifier, filesystem path, mount, credential, or tenant selector. A future authenticated request-scoped resolver may replace that implementation without changing task, Git, Pi, or Workflow persistence authority. This seam does not implement multi-tenancy, authentication, tenant discovery, invitations, quotas, or tenant persistence.

## Workflow ownership boundary

| Concern | Bootstrap workspace responsibility | Workflow responsibility |
| --- | --- | --- |
| Repository and worktree | Resolve one canonical Git worktree and contain application operations to it. | Retain only opaque owner, authority, source, or deployment identities required by an accepted execution contract; do not discover Git roots. |
| Task source | Locate reviewed Tasks JSON and generated output through the mothership document-family configuration. | Compile accepted immutable Task and Workflow definitions into Workflow-owned plans and coordinate their occurrences; do not own Bootstrap task-document discovery or editing. |
| Git | Execute bounded application Git inspection or later reviewed mutation through workspace-scoped adapters. | If separately authorized, retain generic external-effect dispatch, evidence, reconciliation, replay, and outcome semantics; do not execute against a concrete path. |
| Pi sessions | Supply cwd and Pi agent/session scope to the lifecycle-bound Pi SDK peer and preserve Pi-native JSONL authority. | If separately authorized, own generic agent-effect request and observation semantics, not Pi directories, SDK handles, models, or transcripts. |
| Browser and tenancy | Project path-free identity and resolve the one server-configured application context. | Own no browser contract, authentication, workspace registry, tenant resolver, or path-redaction policy. |

Workflow remains the authority for workflow definitions, plans, canonical markings, effect ledgers, restart, replay, reconciliation, and completion. A later Bootstrap/Pi adapter may implement a separately reviewed Workflow external-effect port, but the workspace itself is neither a Workflow run nor a durable effect record.

## Excluded workflow and tenant state

- The workspace contains no Workflow definition, plan, run, marking, invocation, occurrence, attempt, readiness, priority, ownership, or completion state.
- It contains no queue, dispatch ledger, retry policy, checkpoint, replay decision, worker assignment, effect outcome, or scheduler.
- It contains no workspace registry, tenant database, account, credential, authorization grant, invitation, quota, or browser-selected root.
- It does not copy projectkoios.tasks schemas, validators, renderers, fixtures, graph semantics, or compatibility behavior.
- It does not turn Bootstrap into a workflow engine, daemon, generic workspace service, filesystem mount service, or independent persistence authority.

## Future extraction rule

No generic workspace package is justified by the current single Bootstrap consumer. If a second independent non-Workflow application later demonstrates a stable reusable workspace-context contract, cross-repository product architecture must reassess its owner. Reuse alone would not transfer concrete Git, Pi, browser, or tenant policy to projectkoios-workflow.

## Implementation evidence and acceptance

The accepted implementation and exact test mapping are documented in docs/architecture/src/python/projectkoios/bootstrap/console/workspace/index.md. The mapped Python, TypeScript, API, browser, document, production-audit, and independent-review evidence passed without a blocking finding.

- Implement one Python immutable repository-workspace context and nominal single-workspace resolver under projectkoios.bootstrap.console.
- Validate canonical Git worktrees, contained document-family roots, Pi directory resolution, immutable identity, and path-free public projection.
- Prove through control-console configuration, runtime revalidation, and the validated Python-to-Node payload that changed or invalid workspace scope fails before application startup.
- Prove through TypeScript adapter and browser tests that transitional responses expose no absolute repository, task, Git, Pi-session, or shared-space path.
- Complete the real-browser production audit and generated-document checks before accepting the implementation.
