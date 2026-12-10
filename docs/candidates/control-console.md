# Local Pi/OpenUI control-console candidate

## Lifecycle

**Implemented Bootstrap candidate; retention and extraction remain unresolved.**
The current vertical slices provide deterministic Python task-management and
collaboration applications, a loopback Python FastAPI control plane, a
lifecycle-bound framed TypeScript Pi SDK peer, disposable no-tool Pi/OpenUI
generation, one browser-owned Pi-native session, a React control surface, and a
sandboxed renderer. The candidate remains private and does not establish a
stable generic owner.

## Purpose

The candidate provides a local foreground browser view over reviewed Bootstrap
project-management documents. Pi remains the harness for models, sessions,
context, and actions. OpenUI is an optional adaptive renderer over a bounded
typed snapshot; it is not an authority, task registry, workflow engine, or
replacement harness.

The current slice is self-hosting: Python reads the configured authoritative
`specs/json/tasks` documents, renders their task and graph semantics
deterministically, applies explicit digest-guarded task-field edits to JSON and
generated Markdown as ordinary Git working-tree changes, and returns bounded
status and diff review. It can also ask an in-memory Pi session with no tools to
produce an OpenUI Lang view of one selected typed task snapshot and can create
or resume one separately marked Pi-native browser session. That repository
agent receives a reviewed Python-owned set of bounded text read, literal
search, digest-guarded exact edit and create-or-replace, Git status, and
explicit-path Git diff tools.

## Authority and ownership

- Authoritative Tasks JSON remains durable task authority; generated Markdown is review output.
- Python owns derived task and collaboration projections, contained task edits,
  Git evidence, and Pi tool callback effects; it creates no alternate task or
  session store.
- The TypeScript peer owns only Pi SDK handles, ordered events, disposable
  OpenUI generation, and narrow proxy-tool definitions.
- The browser owns no filesystem path, provider credential, direct Git,
  Pi-tool effect, task-status, acceptance, or publication authority.
- Bootstrap owns this candidate while its Project Koios-specific reuse and
  extraction boundary remain unresolved.
- Cross-repository product architecture remains owned by `projectkoios`.
- Domain records and validators remain owned by their repositories.

The candidate does not authorize renaming Bootstrap, changing its remote,
moving domain-console code, or adopting a product-wide `projectkoios.control`
contract outside this bounded implementation.

## Runtime boundary

The application runs as an operator-started local process and binds only to
loopback. Development remains foreground. The installed
`projectkoios-bootstrap console start` command detaches the managed Python
FastAPI server until the matching `console stop` command validates and
terminates it. FastAPI is the sole production HTTP listener; its direct
TypeScript child communicates only through bounded framed stdio.
This is bounded process control, not autostart, an installer, a system service,
or a persistent orchestration daemon. The candidate has no OAuth, account,
remote-access, or deployment boundary.

The application keeps these values only in process memory:

- the active Pi session handle;
- active stream subscriptions;
- accumulated OpenUI response text;
- short-lived preview identities; and
- browser presentation state.

The browser-session transcript is not copied into application storage. Pi's
`SessionManager` remains the only durable session authority and writes its
native JSONL beneath the operator's configured Pi session directory. New
browser sessions carry the exact Pi-native name `Project Koios control console`;
resume accepts an opaque same-cwd session ID and rejects unrelated TUI sessions
and browser-supplied paths.

Shutdown disposes the active handle and loses application memory. The process
controller writes only a disposable PID identity, unpredictable command-line
token, and bounded server log beneath the operating-system temporary directory.
It uses the token to reject PID reuse and removes the state on a normal stop or
when a later start observes a stale PID. The application does not persist a
second transcript, browser task state, previews, queues, checkpoints, or a
runtime database. Logs must omit prompt bodies, response bodies, provider
credentials, and raw task-document content.

## Task document mapping and edits

The Python task-management application reads the single validated Project
Koios document-family source and only the bounded authoritative Tasks JSON root
declared there. It delegates schema, source-evidence, record, graph, and
rendering semantics to the exact pinned mothership `projectkoios.tasks` family,
then maps task nodes, decomposition edges, direct output-to-input dependency
edges, and graph analysis to the existing browser transport records. The
TypeScript peer contains no task repository or graph implementation.

Parsing is deterministic. A model does not decide task identity, decomposition,
dependencies, ordering, value, or estimated size. Task and array order do not
imply priority or execution order. Reads reject traversal, symlinks, special
JSON files, unresolved evidence, invalid graph references, graph cycles, and
configured file-count or byte limits.

The explicit edit API returns a source digest and accepts only editable fields
for the selected existing task. After preparing both temporary files it
rechecks the source digest, file identity, and no-follow parent-directory
identities; validates the proposed document and complete project evidence;
renders through the mothership renderer; replaces the JSON and generated
Markdown relative to verified directory descriptors; and returns
repository-relative Git status and bounded diff evidence with external diff and
text conversion disabled. Post-write validation or Git-review failure restores
both originals only while the exact candidate identities remain current. It
cannot select paths or mutate document identity, task
identity, graph edges, source materials, lifecycle status, review outcomes,
execution authorization, staging, commits, pushes, merges, releases, or
publication.

## Pi boundary

The adaptive-preview slice creates an explicit-cwd Pi SDK session using:

- an in-memory session manager;
- in-memory settings suitable for the bounded host;
- no filesystem or mutation tools;
- no project or global extensions, skills, or prompt templates; and
- only the server-produced typed task snapshot plus the restricted OpenUI
  generation instructions.

The browser-session slice owns exactly one active explicit-cwd `AgentSession`.
It creates, lists, and resumes only Pi-native sessions marked for this console,
projects the active branch without system messages, provider thinking, image
bytes, or session paths, rejects concurrent prompts and replacement while busy,
streams ordered lifecycle and tool evidence, supports explicit abort, and
disposes the handle on shutdown. New sessions enable only proxy-tool names supplied by Python. The proxies
provide opaque workspace identity, bounded UTF-8 read, literal search,
digest-guarded exact edit, digest-guarded create or replace, Git status, and
explicit-path Git diff. Their effects execute as bounded cancellable Python
callbacks against the immutable workspace; TypeScript receives no direct
filesystem or Git authority. Each Bootstrap console instance selects the
reviewed tool subset, limits, search/read defaults, discovery exclusions,
sensitive names, and generic-write protected paths in its own control-console
configuration. Frozen Python `DataObjectModel` dataclasses own the nested
configuration and generate deterministic Draft 2020-12 application and peer
schemas. The root Python configuration composes the exact versioned peer record;
TypeScript consumes the generated peer schema through Zod `fromJSONSchema`
rather than maintaining a parallel handwritten schema. Generic
cross-repository reuse remains a future separately owned
`projectkoios.console` extraction.
Configuration cannot add a tool or weaken containment, identity, digest,
atomic-write, cancellation, document-family, or read-only Git invariants. A
disposable operating-system lease permits one writable agent per worktree, and
all changes remain ordinary uncommitted working-tree changes.

The server may use the operator's existing configured model runtime. That may
transmit selected task snapshots and explicit browser-session prompts to the
configured model provider. The UI names the selected provider and model before
use and requires operator actions. Provider credentials, auth paths, tokens,
and Pi session-file paths never enter browser responses.

## OpenUI boundary

The candidate uses OpenUI Lang as declarative renderer input. It does not render
model-generated JavaScript, JSX, HTML, CSS, or arbitrary component imports.
The prompt and browser share one restricted component library and versioned
contract.

The first component library is presentation-only. It excludes queries,
mutations, arbitrary URLs, images, remote resources, generated HTML, forms,
file inputs, downloads, and custom actions. The renderer receives no
`toolProvider`. Model-defined navigation and action events are ignored.

A preview opens only from an operator click and renders inside a constrained
preview boundary with a restrictive content-security policy. The browser
session offers the same renderer only when an existing assistant response
already contains an OpenUI `root =` program; it never makes a second layout
model call. Malformed or unsupported output produces inspectable diagnostics
and leaves deterministic transcript and task views available.

## Architecture and source documentation

Capability pages describe durable operator-visible behavior across runtime
boundaries. Component pages place shared contracts and cross-language
coordination at the logical parent; optional language overlays describe only
language-specific implementation mechanics. Proposed pages must say that
implementation evidence is absent. A page becomes current only when its mapped
source and validation exist.

Current architecture documentation includes:

- `docs/architecture/capabilities/task-project-dashboard/index.md`;
- `docs/architecture/projectkoios/bootstrap/console/control-plane/index.md`;
- `docs/architecture/projectkoios/bootstrap/console/control-plane/typescript/implementation.md`;
- `docs/architecture/projectkoios/bootstrap/console/collaboration/index.md`;
- `docs/architecture/projectkoios/bootstrap/console/task-management/index.md`; and
- `docs/architecture/projectkoios/bootstrap/console/workspace/index.md`.

Source documentation may become more detailed when implementation complexity
justifies it. It must not create placeholder pages for every planned file or
class.

## Validation and stop conditions

Validation must cover bounded parsing, path containment, malformed input,
checkbox and link preservation, deterministic serialization, loopback binding,
same-origin transport, Pi-native create and exact-ID resume, unrelated-session
rejection, active-branch transcript projection, session disposal, event
ordering, abort, failure recovery, output limits, malformed OpenUI, renderer
sandboxing, and absence of duplicated runtime persistence.

Stop rather than broaden the candidate when:

- authoritative state would need to move out of reviewed repository records;
- the browser would need provider credentials or unrestricted filesystem
  access;
- protected Git operations or automatic agent actions would occur without an
  explicit reviewed authorization boundary;
- OpenUI would require generated code execution or a cloud gateway;
- correct operation would require a daemon, persistent database, or replicated
  work queue; or
- source or domain code with another owner would need to be copied here.

## Revisit and extraction

**Current assessment:** retain the implementation as a Bootstrap-specific
candidate. One self-hosting use proves the boundary but does not yet establish
independent reuse or justify extraction to another owner.

Revisit the owner only after independent bounded use establishes whether the
console is Project Koios-specific coordination tooling, a domain consumer, or a
generic Pi frontend. The repository-configured policy contract and nominal
console boundaries are the intended extraction seam for a future generic
`projectkoios.console` base, while `projectkoios.bootstrap.console` remains the
Bootstrap specialization. That owner move is not part of this slice and
requires separate cross-repository authority. Until then, retain it as a
private, local candidate under Bootstrap and do not rename the repository or
publish a stable package.
