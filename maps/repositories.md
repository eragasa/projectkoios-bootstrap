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
| `projectkoios-bootstrap` | `github.com/eragasa/projectkoios-bootstrap` | Multi-repository operational coordination; incubation of the standalone reusable development Task family and task-management harness for eventual mothership graduation; and Project Koios-specific Pi harness incubation |
| `projectkoios-agent` | `github.com/eragasa/projectkoios-agent` | Deferred reusable agent-domain components |
| `projectkoios-api` | `github.com/eragasa/projectkoios-api` | HTTP API and runtime boundary |
| `projectkoios-courses` | `github.com/eragasa/projectkoios-courses` | Course-related functionality and content |
| `projectkoios-formal` | Not assigned; local-only and remote creation is not authorized | Lean formalization harness, theorem and axiom audits, exact-certificate boundaries, and publication crosswalks |
| `projectkoios-ingestion` | `github.com/eragasa/projectkoios-ingestion` | Historical source for existing pins and evidence; no longer the active `projectkoios.ingestion` implementation owner |
| `projectkoios-laptop` | `github.com/eragasa/projectkoios-laptop` | Private laptop reproducibility and deployment overlay; no live state |
| `projectkoios-obsidian` | `github.com/eragasa/projectkoios-obsidian` | Obsidian integration and vault management |
| `projectkoios-optimization` | `github.com/eragasa/projectkoios-optimization` | Reusable mathematical optimization and numerical-method contracts under `projectkoios.numerics` |
| `projectkoios-pi-git` | `github.com/eragasa/projectkoios-pi-git` | Typed read-only Git integration and Pi extension derived from `@parke.dev/pi-git` |
| `projectkoios-references` | `github.com/eragasa/projectkoios-references` | Consolidated implementation owner for references, ingestion, and search package roots |
| `projectkoios-research` | `github.com/eragasa/projectkoios-research` | Public research-portfolio identity, discovery, and external-project relationships |
| `projectkoios-research-operations` | `github.com/eragasa/projectkoios-research-operations` | Private CONTROL-side grant, compute-credit, application, budget, and sanitized research-harness operations |
| `projectkoios-search` | `github.com/eragasa/projectkoios-search` | Historical source for existing pins and evidence; no longer the active `projectkoios.search` implementation owner |
| `projectkoios-web` | `github.com/eragasa/projectkoios-web` | Browser interface |
| `projectkoios-workflow` | `github.com/eragasa/projectkoios-workflow` | Reusable workflow execution |

## Consolidated package ownership

The active GitHub default branch for `github.com/eragasa/projectkoios-references`
is `main`. At verified GitHub HEAD
`aecd95fe9cc14876e41d2d86fe2af2221a85fa84`, implementation ownership is:

| Python package namespace | Owning repository | Source location |
|---|---|---|
| `projectkoios.references` | `github.com/eragasa/projectkoios-references` | repository root |
| `projectkoios.ingestion` | `github.com/eragasa/projectkoios-references` | `packages/ingestion` |
| `projectkoios.search` | `github.com/eragasa/projectkoios-references` | `packages/search` |

The former `projectkoios-ingestion` and `projectkoios-search` GitHub identities
remain trusted historical sources for existing pins and evidence; they are not
active implementation owners after consolidation. The legacy References
`master` branch remains an untouched historical line; active routing follows
GitHub's default `main` branch. This map update does not archive a repository,
authorize deployment or adoption, or change API or Applications ownership.
Those remain separate downstream follow-ups.

## Ownership routing

`projectkoios-bootstrap` is the incubation owner for the complete reusable
development Task family: `Task`, `DevelopmentTask`, `ArchitectureTask`,
`ImplementationTask`, task-specific schemas, validation, rendering, graph
primitives, fixtures, and migration contracts. Incubate it as the standalone
`projectkoios-tasks` distribution with the stable `projectkoios.tasks` import
namespace, independent of FastAPI, Pi, browser, apartment, Git mutation, and
control-console runtime modules. After reviewed stability gates and separate
cross-repository transfer authorization, move the complete `projectkoios.tasks`
source, tests, schemas, renderers, and fixtures back into the `projectkoios`
mothership and retire the temporary incubation distribution. The mothership
retains general serialization, generic document foundations, and product and
cross-repository architecture throughout. Its current Python and TypeScript
task surfaces remain supported compatibility authorities until the versioned
cutover is separately authorized; incubation and graduation are not yet
implemented.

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

The following sibling directories may exist but are not Git repositories:

- `projectkoios-notes` — local Obsidian vault;
- `projectkoios-spec` — local specification material; and
- `projectkoios.com` — local website material.

Update this map only when repository topology changes. Runtime session status
belongs to Pi, not this file.
