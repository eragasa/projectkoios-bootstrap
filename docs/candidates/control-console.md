# Local Pi/OpenUI control-console candidate

## Lifecycle

**Implemented Bootstrap candidate; retention and extraction remain unresolved.**
The current vertical slices provide a deterministic task and collaboration
view, a loopback Python FastAPI control plane, a lifecycle-bound framed
TypeScript Pi peer, disposable no-tool Pi/OpenUI generation, one browser-owned
Pi-native session, a React control surface, and a sandboxed renderer. The candidate remains private and does not establish a stable generic
owner.

## Purpose

The candidate provides a local foreground browser view over reviewed Bootstrap
project-management documents. Pi remains the harness for models, sessions,
context, and actions. OpenUI is an optional adaptive renderer over a bounded
typed snapshot; it is not an authority, task registry, workflow engine, or
replacement harness.

The current slice is self-hosting: it reads the configured authoritative
`specs/json/tasks` documents, renders their task and graph semantics
deterministically, can ask an in-memory Pi session with no tools to produce an
OpenUI Lang view of one selected typed task snapshot, and can create or resume
one separately marked Pi-native browser session.

## Authority and ownership

- Authoritative Tasks JSON remains durable task authority; generated Markdown is review output.
- The deterministic loader owns only a derived task snapshot for the browser.
- The browser owns no filesystem, provider credential, Git, Pi-tool, or task
  mutation authority.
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

## Task document mapping

The current transitional TypeScript peer reads the single Python-validated
Project Koios document-family source and then only the bounded authoritative
Tasks JSON root declared there. Python owns the browser HTTP and SSE boundary;
the separately tracked task-management slice will move these read projections
into Python without changing document authority. It validates
the configuration and task documents against exact local mirrors of the pinned
Project Koios schemas, verifies source-material hashes and byte counts, and maps
task nodes, decomposition edges, and direct output-to-input dependency edges to
the browser's typed transport records.

Parsing is deterministic. A model does not decide task identity, decomposition,
dependencies, ordering, value, or estimated size. Task and array order do not
imply priority or execution order. The task loader rejects traversal, symlink
escape, unresolved evidence, invalid graph references, graph cycles, and
configured file-count or byte limits.

## Pi boundary

The adaptive-preview slice creates an explicit-cwd Pi SDK session using:

- an in-memory session manager;
- in-memory settings suitable for the bounded host;
- no filesystem or mutation tools;
- no project or global extensions, skills, or prompt templates; and
- only the server-produced typed task snapshot plus the restricted OpenUI
  generation instructions.

The browser-session slice owns exactly one active explicit-cwd `AgentSession`.
It creates and resumes only Pi-native sessions marked for this console, projects
the active branch without system messages, provider thinking, image bytes, or
session paths, rejects concurrent prompts and replacement while busy, streams
ordered lifecycle and tool evidence, supports explicit abort, and disposes the
handle on shutdown. New sessions use an empty tool allowlist. A later tool
boundary requires separate review.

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
boundaries. Source pages describe the actual code, symbols, state, algorithms,
failures, and mapped tests by implementation language. Proposed pages must say
that implementation evidence is absent. A page becomes current only when its
mapped source and validation exist.

Current architecture documentation includes:

- `docs/architecture/capabilities/task-project-dashboard/index.md`;
- `docs/architecture/src/python/projectkoios/bootstrap/console/control-plane/index.md`;
- `docs/architecture/src/python/projectkoios/bootstrap/console/workspace/index.md`; and
- `docs/architecture/src/typescript/projectkoios/control/console/index.md`.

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
- the first slice would require repository mutation or automatic agent action;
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
generic Pi frontend. Until then, retain it as a private, local candidate under
Bootstrap and do not rename the repository or publish a stable package.
