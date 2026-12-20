import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import type { CollaborationSnapshot } from "@projectkoios/core/control/console/contracts/collaboration";
import type {
  TaskProjectSnapshot,
  TaskSnapshot,
} from "@projectkoios/core/control/console/contracts/tasks";
import { DependencyGraphView } from "@projectkoios/core/control/console/openui/dependency-graph";
import { getCollaboration, getProject, getTask } from "./client.js";
import { PiSessionView } from "./PiSessionView.js";

type ViewId = "overview" | "tasks" | "dependencies" | "collaborators" | "active" | "session" | "reviews" | "risks";

const views: Array<{ id: ViewId; label: string; mark: string }> = [
  { id: "overview", label: "Overview", mark: "◫" },
  { id: "tasks", label: "All tasks", mark: "☷" },
  { id: "dependencies", label: "Dependencies", mark: "⌘" },
  { id: "collaborators", label: "Collaborators", mark: "◎" },
  { id: "active", label: "Active work", mark: "◉" },
  { id: "session", label: "Pi session", mark: "π" },
  { id: "reviews", label: "Reviews & handoffs", mark: "◇" },
  { id: "risks", label: "Coordination risks", mark: "△" },
];

function Badge({ value }: { value: string }) {
  return <span className={`status-badge status-${value.toLowerCase().replaceAll(" ", "-")}`}>{value}</span>;
}

function Metric({ label, value, note }: { label: string; value: string | number; note: string }) {
  return <article className="metric-card"><p>{label}</p><strong>{value}</strong><span>{note}</span></article>;
}

function Empty({ children }: { children: ReactNode }) {
  return <p className="empty-state">{children}</p>;
}

type ProjectTask = TaskProjectSnapshot["tasks"][number];
type ProjectDependencyEdge = TaskProjectSnapshot["dependencyEdges"][number];
type TaskTreeNode = { task: ProjectTask; children: TaskTreeNode[] };
type TaskTreeRow = { node: TaskTreeNode; depth: number };

function DisclosureList({ title, values }: { title: string; values: string[] }) {
  if (values.length === 0) return null;
  return <details aria-label={title} className="inspector-disclosure"><summary><span>{title}</span><b>{values.length}</b></summary><ul>{values.map(value => <li key={value}>{value}</li>)}</ul></details>;
}

function taskTree(project: TaskProjectSnapshot): Map<string, TaskTreeNode[]> {
  const nodes = new Map<string, TaskTreeNode>(project.tasks.map(task => [
    task.id,
    { task, children: [] },
  ]));
  const childIds = new Set<string>();
  for (const edge of project.decompositionEdges) {
    const parent = nodes.get(edge.parentId);
    const child = nodes.get(edge.childId);
    if (!parent || !child) continue;
    parent.children.push(child);
    childIds.add(edge.childId);
  }
  const roots = new Map<string, TaskTreeNode[]>();
  for (const task of project.tasks) {
    if (childIds.has(task.id)) continue;
    const documentRoots = roots.get(task.documentId) ?? [];
    documentRoots.push(nodes.get(task.id)!);
    roots.set(task.documentId, documentRoots);
  }
  return roots;
}

function TaskTreeNodeView({
  depth,
  expandedIds,
  node,
  onSelect,
  onToggle,
  selectedId,
  visibleIds,
}: {
  depth: number;
  expandedIds: ReadonlySet<string>;
  node: TaskTreeNode;
  onSelect: (id: string) => void;
  onToggle: (id: string) => void;
  selectedId: string | undefined;
  visibleIds: ReadonlySet<string> | undefined;
}) {
  if (visibleIds && !visibleIds.has(node.task.id)) return null;
  const children = node.children.filter(child => !visibleIds || visibleIds.has(child.task.id));
  const hasChildren = children.length > 0;
  const expanded = hasChildren && expandedIds.has(node.task.id);
  return <div role="none"><div aria-expanded={hasChildren ? expanded : undefined} aria-level={depth + 1} className={`task-tree-node${selectedId === node.task.id ? " selected" : ""}`} role="treeitem" style={{ paddingLeft: `${12 + depth * 18}px` }}>{hasChildren ? <button aria-label={`${expanded ? "Collapse" : "Expand"} children of ${node.task.title}`} className="task-tree-toggle" type="button" onClick={() => onToggle(node.task.id)}>{expanded ? "⌄" : "›"}</button> : <span className="task-tree-leaf" />}<button className="task-tree-select" type="button" onClick={() => onSelect(node.task.id)}><strong>{node.task.title}</strong><small>{node.task.taskId}</small></button>{hasChildren && <span className="task-tree-count">{children.length}</span>}</div>{expanded && <div role="group">{children.map(child => <TaskTreeNodeView depth={depth + 1} expandedIds={expandedIds} key={child.task.id} node={child} onSelect={onSelect} onToggle={onToggle} selectedId={selectedId} visibleIds={visibleIds} />)}</div>}</div>;
}

function flattenedTaskRows(
  roots: TaskTreeNode[],
  expandedIds: ReadonlySet<string>,
  visibleIds: ReadonlySet<string> | undefined,
): TaskTreeRow[] {
  const rows: TaskTreeRow[] = [];
  const visit = (node: TaskTreeNode, depth: number): void => {
    if (visibleIds && !visibleIds.has(node.task.id)) return;
    rows.push({ node, depth });
    if (!expandedIds.has(node.task.id)) return;
    for (const child of node.children) visit(child, depth + 1);
  };
  for (const root of roots) visit(root, 0);
  return rows;
}

function dependencyLayerByTask(project: TaskProjectSnapshot): Map<string, number> {
  const prerequisites = new Map<string, string[]>();
  for (const edge of project.dependencyEdges) {
    const values = prerequisites.get(edge.dependentId) ?? [];
    values.push(edge.prerequisiteId);
    prerequisites.set(edge.dependentId, values);
  }
  const layers = new Map(project.tasks.map(task => [task.id, 0]));
  for (const id of project.dependencies.topologicalOrder) {
    const incoming = prerequisites.get(id) ?? [];
    layers.set(id, incoming.length === 0
      ? 0
      : Math.max(...incoming.map(prerequisite => layers.get(prerequisite) ?? 0)) + 1);
  }
  return layers;
}

function DependencyRoadmap({
  documentTitle,
  edges,
  layerByTask,
  onSelect,
  rows,
  selectedId,
}: {
  documentTitle: string;
  edges: ProjectDependencyEdge[];
  layerByTask: ReadonlyMap<string, number>;
  onSelect: (id: string) => void;
  rows: TaskTreeRow[];
  selectedId: string | undefined;
}) {
  const rowHeight = 50;
  const headerHeight = 34;
  const columnWidth = 126;
  const scrollContainer = useRef<HTMLDivElement>(null);
  const rowById = new Map(rows.map((row, index) => [row.node.task.id, index]));
  const visibleEdges = edges.filter(edge => rowById.has(edge.prerequisiteId) && rowById.has(edge.dependentId));
  const maximumLayer = Math.max(0, ...rows.map(row => layerByTask.get(row.node.task.id) ?? 0));
  const layerCount = maximumLayer + 1;
  const width = Math.max(420, layerCount * columnWidth);
  const height = headerHeight + rows.length * rowHeight;
  const markerId = `dependency-roadmap-arrow-${documentTitle.toLowerCase().replaceAll(/[^a-z0-9]+/gu, "-")}`;
  const relatedIds = new Set<string>();
  if (selectedId) {
    for (const edge of visibleEdges) {
      if (edge.prerequisiteId === selectedId) relatedIds.add(edge.dependentId);
      if (edge.dependentId === selectedId) relatedIds.add(edge.prerequisiteId);
    }
  }
  const selectedRowVisible = Boolean(selectedId && rowById.has(selectedId));
  useEffect(() => {
    if (!selectedId || !selectedRowVisible) return;
    const frame = window.requestAnimationFrame(() => {
      const container = scrollContainer.current;
      const svg = container?.querySelector("svg");
      if (!container || !svg) return;
      const selectedX = (layerByTask.get(selectedId) ?? 0) * columnWidth + columnWidth / 2;
      const containerBounds = container.getBoundingClientRect();
      const svgBounds = svg.getBoundingClientRect();
      const svgOffset = svgBounds.left - containerBounds.left + container.scrollLeft;
      container.scrollTo({
        behavior: "smooth",
        left: Math.max(0, svgOffset + selectedX - container.clientWidth / 2),
      });
    });
    return () => window.cancelAnimationFrame(frame);
  }, [layerByTask, selectedId, selectedRowVisible]);
  return <div className="dependency-roadmap-scroll" ref={scrollContainer}><svg aria-label={`${documentTitle} dependency roadmap`} className="dependency-roadmap" height={height} role="img" viewBox={`0 0 ${width} ${height}`} width={width}><defs><marker id={markerId} markerHeight="6" markerWidth="6" orient="auto" refX="5" refY="3"><path d="M 0 0 L 6 3 L 0 6 z" /></marker></defs>{Array.from({ length: layerCount }, (_, layer) => {
    const x = layer * columnWidth + columnWidth / 2;
    return <g className="dependency-layer" key={layer}><text x={x} y={20}>Layer {layer}</text><line x1={x} x2={x} y1={headerHeight} y2={height} /></g>;
  })}{rows.map((row, index) => <line className="dependency-row-guide" key={row.node.task.id} x1={0} x2={width} y1={headerHeight + (index + 1) * rowHeight} y2={headerHeight + (index + 1) * rowHeight} />)}{visibleEdges.map(edge => {
    const prerequisiteRow = rowById.get(edge.prerequisiteId)!;
    const dependentRow = rowById.get(edge.dependentId)!;
    const x1 = (layerByTask.get(edge.prerequisiteId) ?? 0) * columnWidth + columnWidth / 2;
    const x2 = (layerByTask.get(edge.dependentId) ?? 0) * columnWidth + columnWidth / 2;
    const y1 = headerHeight + prerequisiteRow * rowHeight + rowHeight / 2;
    const y2 = headerHeight + dependentRow * rowHeight + rowHeight / 2;
    const selected = edge.prerequisiteId === selectedId || edge.dependentId === selectedId;
    return <path className={`dependency-roadmap-edge${selected ? " selected" : selectedId ? " muted" : ""}`} d={`M ${x1} ${y1} C ${x1 + 42} ${y1}, ${x2 - 42} ${y2}, ${x2} ${y2}`} data-dependent={edge.dependentId} data-prerequisite={edge.prerequisiteId} key={`${edge.prerequisiteId}:${edge.dependentId}`} markerEnd={`url(#${markerId})`} />;
  })}{rows.map((row, index) => {
    const id = row.node.task.id;
    const x = (layerByTask.get(id) ?? 0) * columnWidth + columnWidth / 2;
    const y = headerHeight + index * rowHeight + rowHeight / 2;
    const state = id === selectedId ? " selected" : relatedIds.has(id) ? " related" : selectedId ? " muted" : "";
    const label = `${row.node.task.title}; dependency layer ${layerByTask.get(id) ?? 0}`;
    return <g className={`dependency-roadmap-node${state}`} key={id}><circle aria-label={label} cx={x} cy={y} data-task-id={id} focusable="true" onClick={() => onSelect(id)} onKeyDown={event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); onSelect(id); } }} r={7} role="button" tabIndex={0} /><title>{label}</title></g>;
  })}</svg></div>;
}

export function App() {
  const [project, setProject] = useState<TaskProjectSnapshot>();
  const [collaboration, setCollaboration] = useState<CollaborationSnapshot>();
  const [task, setTask] = useState<TaskSnapshot>();
  const [selectedId, setSelectedId] = useState<string>();
  const [view, setView] = useState<ViewId>("overview");
  const [navigationCollapsed, setNavigationCollapsed] = useState(false);
  const [inspectorOpen, setInspectorOpen] = useState(false);
  const [inspectorCollapsed, setInspectorCollapsed] = useState(false);
  const [expandedTaskIds, setExpandedTaskIds] = useState<Set<string>>(new Set());
  const [query, setQuery] = useState("");
  const [error, setError] = useState<string>();
  const [collaborationError, setCollaborationError] = useState<string>();

  const refreshCollaboration = useCallback(() => {
    const abort = new AbortController();
    setCollaborationError(undefined);
    void getCollaboration(abort.signal).then(setCollaboration).catch(reason => {
      if (!abort.signal.aborted) setCollaborationError(String(reason));
    });
    return () => abort.abort();
  }, []);

  useEffect(() => {
    const abort = new AbortController();
    void getProject(abort.signal).then(snapshot => {
      setProject(snapshot);
      setSelectedId(snapshot.tasks.find(item => item.taskId === "evolve-control-console")?.id ?? snapshot.tasks[0]?.id);
      const childIds = new Set(snapshot.decompositionEdges.map(edge => edge.childId));
      setExpandedTaskIds(new Set(snapshot.decompositionEdges
        .map(edge => edge.parentId)
        .filter(parentId => !childIds.has(parentId))));
    }).catch(reason => {
      if (!abort.signal.aborted) setError(String(reason));
    });
    const cancelCollaboration = refreshCollaboration();
    return () => { abort.abort(); cancelCollaboration(); };
  }, [refreshCollaboration]);

  useEffect(() => {
    if (!selectedId) return;
    const abort = new AbortController();
    setTask(undefined);
    void getTask(selectedId, abort.signal).then(setTask).catch(reason => {
      if (!abort.signal.aborted) setError(String(reason));
    });
    return () => abort.abort();
  }, [selectedId]);

  useEffect(() => {
    if (!inspectorOpen) return;
    const closeOnEscape = (event: KeyboardEvent): void => {
      if (event.key === "Escape") {
        setInspectorOpen(false);
        setInspectorCollapsed(true);
      }
    };
    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [inspectorOpen]);

  const documentById = useMemo(
    () => new Map(project?.documents.map(document => [document.documentId, document]) ?? []),
    [project],
  );
  const stateByTask = useMemo(
    () => new Map(project?.dependencies.states.map(state => [state.taskId, state]) ?? []),
    [project],
  );
  const taskRootsByDocument = useMemo(
    () => project ? taskTree(project) : new Map<string, TaskTreeNode[]>(),
    [project],
  );
  const parentByChild = useMemo(
    () => new Map(project?.decompositionEdges.map(edge => [edge.childId, edge.parentId]) ?? []),
    [project],
  );
  const taskDependencyLayers = useMemo(
    () => project ? dependencyLayerByTask(project) : new Map<string, number>(),
    [project],
  );
  const visibleTaskIds = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!project || !normalized) return undefined;
    const visible = new Set<string>();
    for (const task of project.tasks) {
      if (!`${task.id} ${task.title} ${task.objective} ${task.value ?? ""}`.toLowerCase().includes(normalized)) continue;
      let current: string | undefined = task.id;
      while (current) {
        visible.add(current);
        current = parentByChild.get(current);
      }
    }
    return visible;
  }, [parentByChild, project, query]);
  const displayedExpandedTaskIds = useMemo(() => {
    if (!visibleTaskIds) return expandedTaskIds;
    const expanded = new Set(expandedTaskIds);
    for (const id of visibleTaskIds) {
      let parent = parentByChild.get(id);
      while (parent) {
        expanded.add(parent);
        parent = parentByChild.get(parent);
      }
    }
    return expanded;
  }, [expandedTaskIds, parentByChild, visibleTaskIds]);

  if (error) return <main className="error-panel">Unable to load the console: {error}</main>;
  if (!project) return <main className="loading">Loading authoritative task JSON…</main>;

  const duplicateClaims = new Map<string, string[]>();
  for (const session of collaboration?.sessions ?? []) {
    if (!session.currentTask) continue;
    const claims = duplicateClaims.get(session.currentTask) ?? [];
    claims.push(session.name);
    duplicateClaims.set(session.currentTask, claims);
  }
  const duplicateTaskClaims = [...duplicateClaims].filter(([, claims]) => claims.length > 1);
  const duplicateSessionNames = [...new Set((collaboration?.sessions ?? [])
    .filter((session, index, all) => all.findIndex(other => other.name === session.name) !== index)
    .map(session => session.name))];
  const riskCount = project.dependencies.cycles.length + duplicateTaskClaims.length + duplicateSessionNames.length + (collaboration?.repository.dirty ? 1 : 0);
  const selectedSummary = project.tasks.find(item => item.id === selectedId);
  const selectTask = (id: string): void => {
    setSelectedId(id);
    setInspectorOpen(true);
    setInspectorCollapsed(false);
  };
  const openInspector = (): void => {
    setInspectorOpen(true);
    setInspectorCollapsed(false);
  };
  const closeInspector = (): void => {
    setInspectorOpen(false);
    setInspectorCollapsed(true);
  };
  const toggleTask = (id: string): void => {
    setExpandedTaskIds(current => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const overview = <>
    <section className="metric-grid">
      <Metric label="Task documents" value={project.documents.length} note="Configured authoritative JSON" />
      <Metric label="Task nodes" value={project.tasks.length} note={`${project.decompositionEdges.length} decomposition assertions`} />
      <Metric label="Dependencies" value={project.dependencyEdges.length} note="Explicit output-to-input assertions" />
      <Metric label="Live Pi sessions" value={collaboration?.sessions.length ?? "—"} note="Exact current repository cwd" />
    </section>
    <section className="dashboard-grid">
      <article className="panel span-two"><p className="eyebrow">Authoritative work</p><h3>Configured task documents</h3>{project.documents.map(document => <div className="document-row" key={document.documentId}><div><strong>{document.title}</strong><small>{document.documentId} · v{document.documentVersion}</small></div><Badge value={document.status} /><span>{document.taskCount} tasks</span></div>)}</article>
      <article className="panel"><div className="panel-heading"><div><p className="eyebrow">Runtime evidence</p><h3>Pi sessions</h3></div><button className="text-button" type="button" onClick={refreshCollaboration}>Refresh</button></div>{collaborationError && <p className="inline-warning">{collaborationError}</p>}{(collaboration?.sessions ?? []).slice(0, 5).map(session => <div className="compact-row" key={session.id}><span className="live-dot" /><div><strong>{session.name}</strong><small>{session.status} · {session.model}</small></div></div>)}{collaboration?.sessionEvidence.state === "available" && collaboration.sessions.length === 0 && <Empty>No connected session reports this repository cwd.</Empty>}</article>
      <article className="panel"><p className="eyebrow">Graph evidence</p><h3>Highest downstream impact</h3>{[...project.dependencies.states].sort((a, b) => b.downstreamImpact - a.downstreamImpact).slice(0, 4).map(state => { const item = project.tasks.find(candidate => candidate.id === state.taskId)!; return <button className="impact-row" type="button" key={state.taskId} onClick={() => selectTask(state.taskId)}><span>{state.downstreamImpact}</span><div><strong>{item.title}</strong><small>{item.taskId}</small></div></button>; })}</article>
      <article className="panel"><p className="eyebrow">Coordination</p><h3>Risks</h3><div className={`risk-score ${riskCount === 0 ? "clear" : ""}`}>{riskCount}</div><p>{riskCount === 0 ? "No deterministic graph or live-evidence collisions detected." : "Review graph and live-evidence warnings."}</p><button className="text-button" type="button" onClick={() => setView("risks")}>Inspect risks →</button></article>
    </section>
  </>;

  const taskTreeView = <section className="panel task-tree-panel"><div className="task-tree-toolbar"><div><p className="eyebrow">Configured Tasks family</p><h3>Task dependency roadmap</h3><small>Dependency layers, not dates or durations</small></div><input value={query} onChange={event => setQuery(event.target.value)} placeholder="Filter tasks" aria-label="Filter tasks" /></div>{project.documents.map(document => {
    const roots = taskRootsByDocument.get(document.documentId) ?? [];
    if (roots.length === 0 || (visibleTaskIds && !roots.some(root => visibleTaskIds.has(root.task.id)))) return null;
    const rows = flattenedTaskRows(roots, displayedExpandedTaskIds, visibleTaskIds);
    const documentEdges = project.dependencyEdges.filter(edge => edge.documentId === document.documentId);
    return <section className="task-tree-document" key={document.documentId}><header><div><strong>{document.title}</strong><small>{document.documentId}</small></div><span>{document.taskCount} tasks · {documentEdges.length} dependencies</span></header><div className="task-roadmap-grid"><div className="task-roadmap-tree"><div className="task-roadmap-label">Task hierarchy</div><div aria-label={`${document.title} task hierarchy`} role="tree">{roots.map(root => <TaskTreeNodeView depth={0} expandedIds={displayedExpandedTaskIds} key={root.task.id} node={root} onSelect={selectTask} onToggle={toggleTask} selectedId={selectedId} visibleIds={visibleTaskIds} />)}</div></div><DependencyRoadmap documentTitle={document.title} edges={documentEdges} layerByTask={taskDependencyLayers} onSelect={selectTask} rows={rows} selectedId={selectedId} /></div></section>;
  })}{visibleTaskIds?.size === 0 && <Empty>No tasks match this filter.</Empty>}</section>;

  const dependencyGraph = <section className="panel graph-panel"><div className="panel-heading"><div><p className="eyebrow">Explicit assertions</p><h3>Task dependencies</h3></div><span className="panel-note">Prerequisite output → dependent input</span></div><DependencyGraphView tasks={project.tasks.map(item => ({ id: item.id, title: item.title, documentStatus: documentById.get(item.documentId)?.status ?? "Unknown", value: item.value ?? "No value", downstreamImpact: stateByTask.get(item.id)?.downstreamImpact ?? 0, selected: item.id === selectedId }))} links={project.dependencyEdges} onSelect={selectTask} /></section>;

  const collaborators = <section className="dashboard-grid"><article className="panel"><p className="eyebrow">Durable authority</p><h3>Humans</h3>{(collaboration?.humans ?? []).map(human => <div className="collaborator-card" key={human.id}><span className="avatar human">H</span><div><strong>{human.name}</strong><p>{human.responsibility}</p><small>Presence: not inferred</small></div></div>)}</article><article className="panel span-two"><div className="panel-heading"><div><p className="eyebrow">Ephemeral evidence</p><h3>Pi agents and sessions</h3></div><button className="text-button" type="button" onClick={refreshCollaboration}>Refresh evidence</button></div>{(collaboration?.sessions ?? []).map(session => <div className="session-row" key={session.id}><span className="avatar agent">π</span><div><strong>{session.name}</strong><small>{session.model} · {session.workspaceId}</small></div><Badge value={session.status} /><span>{session.currentTask ?? "No explicit task"}</span></div>)}{collaboration?.sessionEvidence.state === "available" && collaboration.sessions.length === 0 && <Empty>No Pi sessions currently report this exact repository cwd.</Empty>}{collaboration?.sessionEvidence.state === "unavailable" && <p className="inline-warning">Roster unavailable: {collaboration.sessionEvidence.reason}</p>}</article></section>;

  const activeWork = <section className="dashboard-grid"><article className="panel"><p className="eyebrow">Repository evidence</p><h3>Current checkout</h3><dl className="evidence-list"><dt>Branch</dt><dd>{collaboration?.repository.branch ?? "Unavailable"}</dd><dt>HEAD</dt><dd className="mono">{collaboration?.repository.head.slice(0, 12) ?? "Unavailable"}</dd><dt>Working tree</dt><dd>{collaboration ? (collaboration.repository.dirty ? "Dirty" : "Clean") : "Unavailable"}</dd></dl></article><article className="panel span-two"><p className="eyebrow">Public Pi roster</p><h3>Explicit session task labels</h3>{(collaboration?.sessions ?? []).filter(session => session.currentTask).map(session => <div className="active-work-row" key={session.id}><span className="live-dot" /><div><strong>{session.currentTask}</strong><small>{session.name}</small></div><Badge value={session.status} /></div>)}{(collaboration?.sessions ?? []).every(session => !session.currentTask) && <Empty>No session name declares a current task for this repository.</Empty>}</article></section>;

  const reviews = <section className="panel"><p className="eyebrow">Contract boundary</p><h3>Reviews and handoffs</h3><Empty>The Project Koios Tasks schema does not assert owners, reviewers, handoffs, completion, or response state. This view remains intentionally empty rather than inferring those facts.</Empty><p className="boundary-note">A future reviewed contract may add planned responsibility. Live pi-intercom presence alone does not supply it.</p></section>;

  const risks = <section className="dashboard-grid"><article className="panel"><p className="eyebrow">Task graph</p><h3>Cycles</h3>{project.dependencies.cycles.map(cycle => <p className="risk-item" key={cycle.join(":")}>{cycle.join(" → ")}</p>)}{project.dependencies.cycles.length === 0 && <Empty>None. Configured task documents passed graph validation.</Empty>}</article><article className="panel"><p className="eyebrow">Live coordination</p><h3>Collision warnings</h3>{duplicateTaskClaims.map(([id, claims]) => <p className="risk-item" key={id}>Duplicate explicit task label: {id} ({claims.join(", ")})</p>)}{duplicateSessionNames.map(name => <p className="risk-item" key={name}>Duplicate session name: {name}</p>)}{collaboration?.repository.dirty && <p className="risk-item">Current checkout has uncommitted work.</p>}{duplicateTaskClaims.length + duplicateSessionNames.length === 0 && !collaboration?.repository.dirty && <Empty>None detected.</Empty>}</article><article className="panel"><p className="eyebrow">Explicit limits</p><h3>Not claimed</h3><ul className="plain-list"><li>Priority or readiness</li><li>Completion state</li><li>Human presence</li><li>Response waiting or completion</li><li>Dates, duration, or critical path</li><li>Task ownership from session presence</li></ul></article></section>;

  const content: Record<ViewId, ReactNode> = { overview, tasks: taskTreeView, dependencies: dependencyGraph, collaborators, active: activeWork, session: <PiSessionView />, reviews, risks };

  return <main className={`console-shell${navigationCollapsed ? " navigation-collapsed" : ""}${inspectorCollapsed ? " inspector-collapsed" : ""}`}><aside className="console-nav"><div className="brand"><span className="brand-mark">K</span><div><strong>Project Koios</strong><small>Pi control console</small></div><button aria-label={`${navigationCollapsed ? "Expand" : "Collapse"} navigation`} className="navigation-collapse" type="button" onClick={() => setNavigationCollapsed(value => !value)}>{navigationCollapsed ? "»" : "«"}</button></div><nav aria-label="Console views">{views.map(item => <button aria-label={item.label} className={item.id === view ? "selected" : ""} key={item.id} title={item.label} type="button" onClick={() => { setView(item.id); if (item.id === "session") setInspectorOpen(false); }}><span>{item.mark}</span><span className="nav-label">{item.label}</span>{item.id === "risks" && riskCount > 0 && <b>{riskCount}</b>}</button>)}</nav><div className="nav-footer"><span className="live-dot" /><div><strong>{collaboration?.workspace.label ?? "Loopback console"}</strong><small>JSON-authoritative tasks</small></div></div></aside><section className={`console-workspace${view === "session" ? " session-workspace" : ""}`}><header className="console-header"><div><p className="eyebrow">{views.find(item => item.id === view)?.label}</p><h1>{view === "overview" ? "Coordination at a glance" : views.find(item => item.id === view)?.label}</h1><p>Authoritative structured documents and bounded live evidence remain separate.</p></div><div className="console-header-actions">{view !== "session" && <button aria-controls="task-inspector" aria-expanded={inspectorOpen} className="inspector-toggle" type="button" onClick={openInspector}>Task details</button>}<div className="header-evidence"><span>{collaboration?.repository.branch ?? "branch unavailable"}</span><code>{collaboration?.repository.head.slice(0, 8) ?? "--------"}</code></div></div></header><div className="console-content">{content[view]}</div></section>{view !== "session" && <><button aria-hidden={!inspectorOpen} aria-label="Dismiss task details" className={`task-inspector-backdrop${inspectorOpen ? " open" : ""}`} tabIndex={inspectorOpen ? 0 : -1} type="button" onClick={closeInspector} /><aside aria-label="Task details" className={`task-inspector${inspectorOpen ? " open" : ""}`} id="task-inspector"><header><div><p className="eyebrow">Task node</p><h2>{selectedSummary?.title ?? "Select a task"}</h2>{selectedSummary && <div className="badge-row"><Badge value={documentById.get(selectedSummary.documentId)?.status ?? "Unknown"} /><Badge value={selectedSummary.value ?? "No value"} /><Badge value={selectedSummary.estimatedSize ?? "No estimate"} /></div>}</div><button aria-label="Close task details" className="task-inspector-close" type="button" onClick={closeInspector}>×</button></header>{task ? <><a className="preview-link" href={`/preview.html?task=${encodeURIComponent(task.task.id)}`} target="_blank" rel="noreferrer">Open adaptive preview</a><article className="inspector-objective"><p className="source-path">{task.document.sourcePath}</p><h3>Objective</h3><p>{task.task.objective}</p></article><div className="inspector-disclosures"><DisclosureList title="Inputs" values={task.task.inputs} /><DisclosureList title="Outputs" values={task.task.outputs} /><DisclosureList title="Changes" values={task.task.changes} /><DisclosureList title="Acceptance" values={task.task.acceptance} /><DisclosureList title="Non-goals" values={task.task.nonGoals} />{task.task.sourceBindings.length > 0 && <details aria-label="Requirements sources" className="inspector-disclosure"><summary><span>Requirements sources</span><b>{task.task.sourceBindings.length}</b></summary><div className="inspector-source-list">{task.task.sourceBindings.map(binding => <p key={`${binding.sourceId}:${binding.sourceLabel}`}><code>{binding.sourceId}</code><span>{binding.sourceLabel}</span></p>)}</div></details>}</div></> : selectedId ? <p className="loading-inline">Loading task…</p> : <Empty>No task selected.</Empty>}</aside></>}</main>;
}
