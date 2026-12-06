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
| `projectkoios-bootstrap` | `github.com/eragasa/projectkoios-bootstrap` | Multi-repository operational coordination and Project Koios-specific Pi harness incubation |
| `projectkoios-agent` | `github.com/eragasa/projectkoios-agent` | Deferred reusable agent-domain components |
| `projectkoios-api` | `github.com/eragasa/projectkoios-api` | HTTP API and runtime boundary |
| `projectkoios-courses` | `github.com/eragasa/projectkoios-courses` | Course-related functionality and content |
| `projectkoios-formal` | Not assigned; local-only and remote creation is not authorized | Lean formalization harness, theorem and axiom audits, exact-certificate boundaries, and publication crosswalks |
| `projectkoios-ingestion` | `github.com/eragasa/projectkoios-ingestion` | Source ingestion and document processing |
| `projectkoios-laptop` | `github.com/eragasa/projectkoios-laptop` | Private laptop reproducibility and deployment overlay; no live state |
| `projectkoios-obsidian` | `github.com/eragasa/projectkoios-obsidian` | Obsidian integration and vault management |
| `projectkoios-optimization` | `github.com/eragasa/projectkoios-optimization` | Reusable mathematical optimization and numerical-method contracts under `projectkoios.numerics` |
| `projectkoios-pi-git` | `github.com/eragasa/projectkoios-pi-git` | Typed read-only Git integration and Pi extension derived from `@parke.dev/pi-git` |
| `projectkoios-references` | `github.com/eragasa/projectkoios-references` | References and citations |
| `projectkoios-research` | `github.com/eragasa/projectkoios-research` | Public research-portfolio identity, discovery, and external-project relationships |
| `projectkoios-research-operations` | `github.com/eragasa/projectkoios-research-operations` | Private CONTROL-side grant, compute-credit, application, budget, and sanitized research-harness operations |
| `projectkoios-search` | `github.com/eragasa/projectkoios-search` | Search and indexing |
| `projectkoios-web` | `github.com/eragasa/projectkoios-web` | Browser interface |
| `projectkoios-workflow` | `github.com/eragasa/projectkoios-workflow` | Reusable workflow execution |

## Ownership routing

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
