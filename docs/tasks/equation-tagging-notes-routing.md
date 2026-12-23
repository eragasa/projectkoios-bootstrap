<!-- Generated from specs/json/tasks/equation-tagging-notes-routing.json. -->

# Route explicit equation tags from semantic documents into Notes

> **GENERATED MARKDOWN.**
> [`specs/json/tasks/equation-tagging-notes-routing.json`](../../specs/json/tasks/equation-tagging-notes-routing.json) is authoritative.
> Render this file with `python3.14 -m tools.render_documents --family Tasks --source specs/json/tasks/equation-tagging-notes-routing.json --write`; do not edit it independently.

- Task document ID: `projectkoios.tasks.equation-tagging-notes-routing`
- Document version: `0.1.1`
- Status: **Draft**
- Source SHA-256: `1e8609b88c52bf0c91202c536a2e65edadb40277a2f9a28be95a65b5231ca480`

## Purpose

Separate the operator's displayed-equation and Notes numbering requirement from the active Workflow fixture, route generic equation-environment and tag semantics to the Project Koios mothership, route HTML preservation to References rendering, route citekey-qualified Notes projection to Obsidian, and keep non-Git vault mutation behind explicit review and apply authority.

## Identity and graph semantics

Task IDs are stable human-readable slugs scoped to this document. The complete reference is `projectkoios.tasks.equation-tagging-notes-routing#<task_id>`. Array order does not imply priority, execution order, or dependency.

Decomposition states contribution to a composite outcome. Dependencies are separate direct output-to-input assertions. Neither relation authorizes execution.

## Requirements sources

| Source ID | Repository path | SHA-256 | Bytes |
| --- | --- | --- | --- |
| `bootstrap-agent-boundary` | AGENTS.md | `7249e8d31ab454c43944f15bb5aac89118fa8357ddf81f308e58eb84cf9be857` | 6034 |
| `repository-ownership-map` | maps/repositories.md | `4c0eb2c99b3b110a0b6ff9ff59b6614e20704202e8ec8d6c218ef8fa7a753f9d` | 10380 |
| `task-context-preflight` | docs/tasks/coordination/task-context-preflight/index.md | `8220cbeffea5e660d1d6c5d1e8dca0a53fe7c94ca8a6393772ebc94ebf8a4b51` | 4280 |

## Tasks

### `coordinate-equation-tagging-notes` — Coordinate tagged display equations and Notes numbering

Define one owner-correct sequence from generic semantic display mathematics through References rendering to citekey-qualified Notes projection without mixing the work into the active Workflow document-provision fixture.

- Value: `coordination`
- Estimated size: `large`
- Requirements bindings: `bootstrap-agent-boundary` (Owner routing, non-Git state, and protected-operation boundaries), `repository-ownership-map` (Mothership semantics, consolidated References rendering, and Obsidian vault ownership), `task-context-preflight` (Cross-worktree overlap and missing-task verification)

#### Inputs

- Operator requirement: every displayed equation renders through an equation, align, or gather environment with an explicit tag, and Notes preserves cited numbering as citekey.eq_id.
- Project Koios main 174f074b53de86eb06658bfd4768f1befa3cdf5d with the Mothership-owned SemanticDocument DisplayMath and renderers.
- References main 7f259105406ad318b481ca92e0037b6609977886 with projectkoios.rendering and merged semantic-document consumption.
- Obsidian main 21820e9fb06306960187cd5853c8b5da45bdcd55 with reference-note projection and protected-section materialization.
- The non-Git Notes vault remains external operator state.

#### Outputs

- A reviewed dependency chain for semantic equation environments and tags, References HTML preservation, Obsidian citekey-qualified projection, and separately authorized vault application.

#### Changes

- Route generic DisplayMath environment and visible-tag semantics to the Project Koios mothership.
- Route preservation of those reviewed semantics in HTML to projectkoios.rendering in References.
- Route the Notes-specific citekey.eq_id convention and protected-section projection to projectkoios-obsidian.
- Keep actual non-Git Notes vault edits behind a reviewed dry run, content preconditions, and explicit apply authorization.
- Keep the active References Workflow reference-document provision fixture unchanged and independently writable.
- Do not reuse the stale dirty References equation-candidate worktree or infer authority from inactive predecessor integration branches.

#### Acceptance

- Every concern has one repository owner and an exact proposed owner task identity.
- The semantic contract distinguishes generic equation environment and tag state from the Notes citekey qualification convention.
- References rendering preserves reviewed semantic state but does not invent source numbering or mutate Notes.
- Obsidian projection preserves cited numbering and human-owned note content without direct unreviewed vault writes.
- No equation work is added to the Workflow fixture branch.

#### Non-goals

- Change scientific equation meaning, validate mathematical correctness, or infer source numbering.
- Make References or Obsidian a second semantic-document authority.
- Edit the non-Git Notes vault as part of routing or implementation review.
- Resume or overwrite stale uncommitted equation-detection work.
- Merge, release, deploy, publish, or migrate owner data without separate authorization.

### `define-tagged-display-equation-contract` — Define explicit tagged display-equation semantics

Evolve the Mothership-owned SemanticDocument display-math contract so reviewed display equations carry an explicit equation, align, or gather environment and visible tag without transferring domain numbering policy into generic semantics.

- Value: `semantic-authority`
- Estimated size: `medium`
- Requirements bindings: `repository-ownership-map` (Mothership ownership of reusable semantic-document contracts), `task-context-preflight` (Existing semantic-documents task and worktree overlap evidence)

#### Inputs

- Project Koios main 174f074b53de86eb06658bfd4768f1befa3cdf5d.
- Existing projectkoios.docs.semantic.blocks.display_math.DisplayMath, model-first schema, TypeScript counterpart, Markdown renderer, and LaTeX renderer.
- Operator requirement for equation, align, or gather environments with explicit tags.

#### Outputs

- A separately reviewed Mothership task projectkoios.tasks.display-equation-tagging and merged semantic contract consumed by downstream renderers.

#### Changes

- Define a closed display environment contract containing equation, align, and gather.
- Represent one explicit nonempty visible tag separately from the semantic cross-reference label.
- Render LaTeX using the selected environment and an explicit tag command, retaining an optional safe label.
- Preserve equivalent environment and tag information in deterministic Markdown output rather than reducing it to untagged display delimiters.
- Update Python and TypeScript semantic records, model-first schemas, reconstruction, canonical serialization, architecture, fixtures, and independent rendering oracles.
- Make an explicit compatibility and migration decision for existing serialized DisplayMath values; do not fabricate tags silently.

#### Acceptance

- New reviewed display equations cannot render without an explicit equation, align, or gather environment and visible tag.
- Environment, tag, and label round trip independently through Python, TypeScript, JSON Schema, and canonical serialization.
- LaTeX output contains the exact selected begin and end environment plus an explicit tag command.
- Markdown output preserves the same reviewed environment and tag information for downstream consumers.
- Existing wire compatibility is either preserved deliberately or migrated through an explicit reviewed version boundary.

#### Non-goals

- Define citekey.eq_id as a universal semantic tag format.
- Infer tags from list position, source order, labels, or equation content.
- Interpret LaTeX mathematics or validate scientific correctness.
- Add HTML rendering, Notes projection, extraction, or vault mutation to the mothership.

### `preserve-equation-tags-in-references-rendering` — Preserve tagged equations in References HTML rendering

Consume the merged Mothership tagged display-math contract in projectkoios.rendering and preserve environment, visible tag, label, source references, and safe opaque expression bytes in deterministic HTML.

- Value: `rendering-fidelity`
- Estimated size: `medium`
- Requirements bindings: `repository-ownership-map` (References ownership of projectkoios.rendering), `task-context-preflight` (References worktree and predecessor semantic-renderer evidence)

#### Inputs

- A merged Mothership tagged DisplayMath contract and exact Project Koios revision.
- References main 7f259105406ad318b481ca92e0037b6609977886 and the merged semantic-document HTML renderer.

#### Outputs

- A separately reviewed References task projectkoios.tasks.semantic-equation-tag-rendering and merged deterministic HTML support for tagged display mathematics.

#### Changes

- Repin References to the exact merged Mothership contract before implementation.
- Render equation, align, and gather semantics without inventing, renumbering, or dropping the visible tag.
- Preserve the semantic label and source references independently from the visible tag.
- Keep expression content opaque and escaped according to the existing HTML safety boundary.
- Add exact equation, align, gather, tag, label, citation, malformed-input, and injection-resistance fixtures and independent HTML oracles.
- Retain projectkoios.rendering as a presentation consumer rather than semantic or Notes authority.

#### Acceptance

- HTML output retains the exact reviewed environment and tag for equation, align, and gather cases.
- No renderer-generated numbering replaces the semantic tag.
- Labels, source references, and expression content remain distinct and deterministic.
- Unsafe markup cannot escape the reviewed math-rendering boundary.
- The full References document workspace and rendering package validation passes.

#### Non-goals

- Create citekey-qualified Notes tags.
- Extract equations from PDFs or decide equation identity.
- Mutate the Notes vault or add publication behavior.
- Mix this work into the active Workflow owner-fixture branch.

### `project-cited-equation-tags-to-notes` — Project cited equation numbering into Notes

Extend the Obsidian reference-note projection contract so an application-supplied citekey and cited source equation identifier produce the exact visible tag citekey.eq_id while preserving source numbering and human-owned note content.

- Value: `citation-fidelity`
- Estimated size: `medium`
- Requirements bindings: `repository-ownership-map` (Obsidian integration and vault-management ownership), `task-context-preflight` (Existing reference-projection backlog and absence of active owner lane)

#### Inputs

- A merged tagged DisplayMath contract and References rendering support.
- Obsidian main 21820e9fb06306960187cd5853c8b5da45bdcd55.
- Existing OBS-EQUATION-01 and protected reference-note materialization boundaries.
- Application-supplied citekey, source equation identifier, expression, source locators, and verification-region links.

#### Outputs

- A separately reviewed Obsidian task projectkoios.tasks.cited-equation-note-projection and deterministic dry-run projection using explicit tags of the form citekey.eq_id.

#### Changes

- Extract OBS-EQUATION-01 into one authoritative owner task rather than duplicating the backlog item.
- Validate citekey and source equation identifier as separate application-supplied identities and compose the exact visible tag citekey.eq_id.
- Preserve the source equation identifier rather than replacing it with note list position or a generated sequence.
- Render projected display mathematics through the reviewed equation, align, or gather environment with an explicit tag command.
- Retain source labels, source links, verification-region links, uncertainty markers, and correction provenance.
- Use the existing protected-section planner, content-precondition hash, reviewable diff, and explicit apply boundary.

#### Acceptance

- A cited equation with citekey example2026 and source identifier 7 renders with the exact visible tag example2026.7.
- Equation, align, and gather projections retain source numbering, semantic tag state, and source verification links.
- Uncertain symbols remain marked and are not silently normalized.
- Planning and diff perform no vault mutation and preserve all human-owned text outside management markers.
- Synthetic temporary-vault tests cover normal, collision, stale-precondition, malformed-identity, uncertain-symbol, and unchanged replay behavior.

#### Non-goals

- Choose citekeys, infer source equation identifiers, verify mathematical correctness, or accept scientific claims.
- Write the operator's non-Git Notes vault during implementation or automated validation.
- Change References semantic or rendering authority.
- Create an autonomous regeneration or publication service.

### `gate-non-git-notes-application` — Gate application to the non-Git Notes vault

Keep reviewed equation projection implementation and synthetic validation separate from any mutation of the operator's non-Git Notes vault.

- Value: `operator-control`
- Estimated size: `small`
- Requirements bindings: `bootstrap-agent-boundary` (Non-Git state and protected-operation boundaries), `repository-ownership-map` (Obsidian ownership of vault-management behavior)

#### Inputs

- A merged and validated Obsidian cited-equation projection implementation.
- A reviewed dry-run plan and diff against an explicitly selected Notes vault root.

#### Outputs

- An explicit operator apply decision, or a closed no-apply decision, for the selected non-Git Notes changes.

#### Changes

- Require an explicit vault root, bounded note inventory, dry-run plan, content hashes, and reviewable section diff.
- Require the operator to approve the exact proposed note paths and bytes before apply.
- Apply through the Obsidian protected-section materializer with precondition revalidation and atomic per-note writes.
- Stop on stale content, unmanaged overlap, invalid tags, escaping paths, symlinks, or partial evidence.

#### Acceptance

- No non-Git vault file changes before an explicit apply instruction naming the reviewed plan.
- Every applied note preserves human-owned sections and carries the exact reviewed citekey.eq_id tag.
- Apply results identify changed, unchanged, rejected, and stale notes without creating a persistent queue or checkpoint store.

#### Non-goals

- Treat task or code approval as vault-apply authorization.
- Store the private Notes vault, generated plan, or runtime apply state in Bootstrap.
- Automatically resolve stale notes, scientific uncertainty, or citation conflicts.

## Decomposition

| Parent task | Child task | Contribution |
| --- | --- | --- |
| `coordinate-equation-tagging-notes` | `define-tagged-display-equation-contract` | Defines reusable equation, align, or gather environment and explicit visible-tag semantics. |
| `coordinate-equation-tagging-notes` | `preserve-equation-tags-in-references-rendering` | Preserves merged semantic equation state in deterministic HTML without renumbering. |
| `coordinate-equation-tagging-notes` | `project-cited-equation-tags-to-notes` | Applies the Notes-specific citekey.eq_id convention through protected projection. |
| `coordinate-equation-tagging-notes` | `gate-non-git-notes-application` | Separates implementation and dry-run review from mutation of the operator's non-Git vault. |

## Dependencies

| Prerequisite task | Required output | Dependent task | Consumed input | Rationale |
| --- | --- | --- | --- | --- |
| `define-tagged-display-equation-contract` | A separately reviewed Mothership task projectkoios.tasks.display-equation-tagging and merged semantic contract consumed by downstream renderers. | `preserve-equation-tags-in-references-rendering` | A merged Mothership tagged DisplayMath contract and exact Project Koios revision. | References rendering must consume rather than invent equation environment and tag semantics. |
| `preserve-equation-tags-in-references-rendering` | A separately reviewed References task projectkoios.tasks.semantic-equation-tag-rendering and merged deterministic HTML support for tagged display mathematics. | `project-cited-equation-tags-to-notes` | A merged tagged DisplayMath contract and References rendering support. | Notes projection should preserve the reviewed semantic and rendering chain before applying its citekey-qualified convention. |
| `project-cited-equation-tags-to-notes` | A separately reviewed Obsidian task projectkoios.tasks.cited-equation-note-projection and deterministic dry-run projection using explicit tags of the form citekey.eq_id. | `gate-non-git-notes-application` | A merged and validated Obsidian cited-equation projection implementation. | The operator must review deterministic owner output before any non-Git Notes mutation. |
