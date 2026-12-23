# Project Koios repository map

Project Koios Git repositories are sibling directories beneath one operator
workspace. Resolve paths relative to this repository's parent directory; do not
encode a machine-specific absolute path. The GitHub identity column is the
trusted canonical host/owner/repository mapping. Local checkout origins are
consistency evidence and must match it; they do not redefine repository
authority.

| Repository | GitHub identity | Coordination purpose |
|---|---|---|
| `projectkoios` | `github.com/eragasa/projectkoios` | Mothership: product architecture and cross-repository decisions |
| `projectkoios-bootstrap` | `github.com/eragasa/projectkoios-bootstrap` | Multi-repository operational coordination and Project Koios-specific task-management and Pi harness incubation |
| `projectkoios-agent` | `github.com/eragasa/projectkoios-agent` | Deferred reusable agent-domain components |
| `projectkoios-applications` | `github.com/eragasa/projectkoios-applications` | Cross-capability application composition, scientific/application policy, recipes, and application evidence/outcomes |
| `projectkoios-api` | `github.com/eragasa/projectkoios-api` | HTTP API and runtime boundary |
| `projectkoios-courses` | `github.com/eragasa/projectkoios-courses` | Course-related functionality and content |
| `projectkoios-formal` | Not assigned; local-only and remote creation is not authorized | Lean formalization harness, theorem and axiom audits, exact-certificate boundaries, and publication crosswalks |
| `projectkoios-ingestion` | `github.com/eragasa/projectkoios-ingestion` | Historical source for existing pins and evidence; no longer the active `projectkoios.ingestion` implementation owner |
| `projectkoios-laptop` | `github.com/eragasa/projectkoios-laptop` | Private laptop reproducibility and deployment overlay; no live state |
| `projectkoios-nuclear` | Not assigned; local-only and remote creation is not authorized | Nuclear-domain synthetic detector identities, evidence-contract specializations, defect fixtures, scientific limitations, and domain conformance; no generic PhysKit ownership, application composition, inference transport, equipment control, safety, dose, compliance, or deployment authority |
| `projectkoios-obsidian` | `github.com/eragasa/projectkoios-obsidian` | Obsidian integration and vault management |
| `projectkoios-optimization` | `github.com/eragasa/projectkoios-optimization` | Reusable mathematical optimization and numerical-method contracts under `projectkoios.numerics` |
| `projectkoios-pi-git` | `github.com/eragasa/projectkoios-pi-git` | Typed read-only Git integration and Pi extension derived from `@parke.dev/pi-git` |
| `projectkoios-power` | Not assigned; local-only and remote creation is not authorized | Power-domain synthetic identities, measurement-evidence specializations, defect fixtures, bounded outputs/evaluations, scientific limitations, and domain conformance; no generic PhysKit, generic simulation, application composition, telemetry/SCADA, equipment-control, inference, or deployment ownership |
| `projectkoios-references` | `github.com/eragasa/projectkoios-references` | Consolidated implementation owner for references, ingestion, search, and rendering package roots |
| `projectkoios-research` | `github.com/eragasa/projectkoios-research` | Public research-portfolio identity, discovery, and external-project relationships |
| `projectkoios-research-operations` | `github.com/eragasa/projectkoios-research-operations` | Private CONTROL-side grant, compute-credit, application, budget, and sanitized research-harness operations |
| `projectkoios-search` | `github.com/eragasa/projectkoios-search` | Historical source for existing pins and evidence; no longer the active `projectkoios.search` implementation owner |
| `projectkoios-simulations` | `github.com/eragasa/projectkoios-simulations` | Generic simulation abstractions, simulator-neutral configuration and result identity, and provider integrations; no power-domain evidence or application-composition ownership |
| `projectkoios-web` | `github.com/eragasa/projectkoios-web` | Browser interface |
| `projectkoios-workflow` | `github.com/eragasa/projectkoios-workflow` | Reusable workflow execution |
| `physkit` | `github.com/eragasa/projectkoios-physkit` | Reusable computational-physics models, units, counting/calibration mathematics, uncertainty, and visualization; canonical repository and distribution name: `projectkoios-physkit` |

## Consolidated package ownership

The active GitHub default branch for `github.com/eragasa/projectkoios-references`
is `main`. At verified GitHub HEAD
`adf5bc6f4d5b7432d9df3147aaa369d46d624a75`, implementation ownership is:

| Python package namespace | Owning repository | Source location |
|---|---|---|
| `projectkoios.references` | `github.com/eragasa/projectkoios-references` | repository root |
| `projectkoios.ingestion` | `github.com/eragasa/projectkoios-references` | `packages/ingestion` |
| `projectkoios.search` | `github.com/eragasa/projectkoios-references` | `packages/search` |
| `projectkoios.rendering` | `github.com/eragasa/projectkoios-references` | `packages/rendering` |

The former `projectkoios-ingestion` and `projectkoios-search` GitHub identities
remain trusted historical sources for existing pins and evidence; they are not
active implementation owners after consolidation. The legacy References
`master` branch remains an untouched historical line; active routing follows
GitHub's default `main` branch. This map update does not archive a repository,
authorize deployment or adoption, or change API or Applications ownership.
Those remain separate downstream follow-ups.

## Ownership routing

The `projectkoios` mothership owns the complete reusable `projectkoios.tasks`
vertical slice: `Task`, `DevelopmentTask`, `ArchitectureTask`,
`ImplementationTask`, task-specific schemas, validation, rendering, graph
primitives, fixtures, conformance, and compatibility-preserving evolution.
The current Bootstrap integration preserves the existing schema, combined
`DevelopmentTask` wire contract, and canonical serialization for unchanged
mappings; it requires no Task-family schema or authoritative-document migration.
Any future schema or document migration requires separate reviewed authorization
and remains mothership-owned. `projectkoios-bootstrap` owns the task-management
and Pi harness application that consumes those semantics; it does not own or
publish a second task package or schema authority.

`projectkoios-bootstrap` also owns repository-workspace application
composition for its control console: selection of one configured canonical Git
worktree, the contained task-document scope, bounded Git scope, Pi agent and
session scope, path-free browser identity, and the initial single-workspace
resolver. This application context is not reusable workflow execution.
`projectkoios-workflow` owns workflow definitions, markings, execution,
retained effects, restart, replay, reconciliation, and completion semantics. A
future Bootstrap/Pi integration may implement a reviewed Workflow external-
effect port, but concrete repository paths, task roots, Pi session directories,
browser projection, authentication, and workspace resolution remain outside
Workflow.

`projectkoios-optimization` owns reusable mathematical numerics in the
`projectkoios.numerics` namespace. Route reusable linear algebra,
finite-periodic numerical geometry, gauge and frame transport numerics,
fitting, selection, assignment, sampling, root-finding, and numerical
inference contracts there after capability-specific review.

Each consuming domain owner retains responsibility for scientific units,
model meaning, domain thresholds, evidence interpretation, acceptance, and
publication claims. `ksdft2effmass` is one consumer and has no exclusive claim
to physical or scientific interpretation; routing one of its reusable
numerical mechanisms does not transfer that interpretation to
`projectkoios-optimization`.

`projectkoios-power` is the accepted local-only owner for the
`projectkoios.power` synthetic regular-power evidence boundary. Its
architecture and candidate-research scaffold exists at local revision
`c7745774f4e0f2e16cd536201ea150b0a1c1d9f4` with no configured remote and no
implementation. It owns only power-domain synthetic source, load, storage,
topology, branch, meter, configuration, observation, and domain-link
identities; declared evidence defects; bounded output and evaluation schemas;
conformance; and explicit scientific limitations.

`projectkoios-physkit` retains generic physics and mathematics, units and
quantities, electrical and physical relations, calibration and uncertainty
mathematics, numerical integration, and generic visualization.
`projectkoios-simulations` retains generic simulation abstractions,
simulator-neutral configuration and result identity, and provider
integrations. `projectkoios-applications` retains cross-capability composition,
policy, recipes, review questions, workflow definitions, and application
outcomes. Evidence, Workflow, API, Web, inference, deployment, protocol
transport, private storage, and equipment-control owners remain separate.
PhysKit, Simulations, and generic evidence owners must not import Power; Power
must not import Applications.

The owner-local candidate note records FUXA with synthetic one-way MQTT or
Modbus-shaped telemetry plus pandapower or a smaller deterministic power model
as a leading later evaluation hypothesis; Rapid SCADA as a heavier later
candidate; GridLAB-D and mosaik as simulation or co-simulation candidates;
open62541 as a possible OPC UA building block; and OpenPLC v4, MiniCPS, and
Conpot as deferred or out of scope for the first read-only pilot. This routing
adopts, downloads, installs, executes, pins, or integrates none of them. It
creates no SCADA stack, command path, hardware authority, mains or grid-tie
behavior, switching, dispatch, protection, inference, deployment, compliance,
or operational authority.

The following sibling directories may exist but are not Git repositories:

- `projectkoios-notes` — local Obsidian vault;
- `projectkoios-spec` — local specification material; and
- `projectkoios.com` — local website material.

Update this map only when repository topology changes. Runtime session status
belongs to Pi, not this file.
