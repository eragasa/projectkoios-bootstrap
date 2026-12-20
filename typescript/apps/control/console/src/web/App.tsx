import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import type { CollaborationSnapshot } from "@projectkoios/core/control/console/contracts/collaboration";
import type {
  TaskProjectSnapshot,
  TaskSnapshot,
} from "@projectkoios/core/control/console/contracts/tasks";
import { DependencyGraphView } from "@projectkoios/core/control/console/openui/dependency-graph";
import { getCollaboration, getProject, getTask } from "./client.js";
import { PiSessionView } from "./PiSessionView.js";
import { ConsoleHeader } from "@projectkoios/core/control/console/ui/ConsoleHeader";
import {
  ConsoleNavigation,
  type ConsoleViewId,
} from "@projectkoios/core/control/console/ui/ConsoleNavigation";
import { Badge, Empty, Metric } from "@projectkoios/core/control/console/ui/ConsolePrimitives";
import { TaskInspector } from "@projectkoios/core/control/console/ui/TaskInspector";
import { TaskRoadmapView } from "@projectkoios/core/control/console/ui/tasks/TaskRoadmapView";

export function App() {
  const [project, setProject] = useState<TaskProjectSnapshot>();
  const [collaboration, setCollaboration] = useState<CollaborationSnapshot>();
  const [task, setTask] = useState<TaskSnapshot>();
  const [selectedId, setSelectedId] = useState<string>();
  const [view, setView] = useState<ConsoleViewId>("overview");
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

  const taskTreeView = <TaskRoadmapView expandedTaskIds={expandedTaskIds} onQueryChange={setQuery} onSelect={selectTask} onToggle={toggleTask} project={project} query={query} selectedId={selectedId} />;

  const dependencyGraph = <section className="panel graph-panel"><div className="panel-heading"><div><p className="eyebrow">Explicit assertions</p><h3>Task dependencies</h3></div><span className="panel-note">Prerequisite output → dependent input</span></div><DependencyGraphView tasks={project.tasks.map(item => ({ id: item.id, title: item.title, documentStatus: documentById.get(item.documentId)?.status ?? "Unknown", value: item.value ?? "No value", downstreamImpact: stateByTask.get(item.id)?.downstreamImpact ?? 0, selected: item.id === selectedId }))} links={project.dependencyEdges} onSelect={selectTask} /></section>;

  const collaborators = <section className="dashboard-grid"><article className="panel"><p className="eyebrow">Durable authority</p><h3>Humans</h3>{(collaboration?.humans ?? []).map(human => <div className="collaborator-card" key={human.id}><span className="avatar human">H</span><div><strong>{human.name}</strong><p>{human.responsibility}</p><small>Presence: not inferred</small></div></div>)}</article><article className="panel span-two"><div className="panel-heading"><div><p className="eyebrow">Ephemeral evidence</p><h3>Pi agents and sessions</h3></div><button className="text-button" type="button" onClick={refreshCollaboration}>Refresh evidence</button></div>{(collaboration?.sessions ?? []).map(session => <div className="session-row" key={session.id}><span className="avatar agent">π</span><div><strong>{session.name}</strong><small>{session.model} · {session.workspaceId}</small></div><Badge value={session.status} /><span>{session.currentTask ?? "No explicit task"}</span></div>)}{collaboration?.sessionEvidence.state === "available" && collaboration.sessions.length === 0 && <Empty>No Pi sessions currently report this exact repository cwd.</Empty>}{collaboration?.sessionEvidence.state === "unavailable" && <p className="inline-warning">Roster unavailable: {collaboration.sessionEvidence.reason}</p>}</article></section>;

  const activeWork = <section className="dashboard-grid"><article className="panel"><p className="eyebrow">Repository evidence</p><h3>Current checkout</h3><dl className="evidence-list"><dt>Branch</dt><dd>{collaboration?.repository.branch ?? "Unavailable"}</dd><dt>HEAD</dt><dd className="mono">{collaboration?.repository.head.slice(0, 12) ?? "Unavailable"}</dd><dt>Working tree</dt><dd>{collaboration ? (collaboration.repository.dirty ? "Dirty" : "Clean") : "Unavailable"}</dd></dl></article><article className="panel span-two"><p className="eyebrow">Public Pi roster</p><h3>Explicit session task labels</h3>{(collaboration?.sessions ?? []).filter(session => session.currentTask).map(session => <div className="active-work-row" key={session.id}><span className="live-dot" /><div><strong>{session.currentTask}</strong><small>{session.name}</small></div><Badge value={session.status} /></div>)}{(collaboration?.sessions ?? []).every(session => !session.currentTask) && <Empty>No session name declares a current task for this repository.</Empty>}</article></section>;

  const reviews = <section className="panel"><p className="eyebrow">Contract boundary</p><h3>Reviews and handoffs</h3><Empty>The Project Koios Tasks schema does not assert owners, reviewers, handoffs, completion, or response state. This view remains intentionally empty rather than inferring those facts.</Empty><p className="boundary-note">A future reviewed contract may add planned responsibility. Live pi-intercom presence alone does not supply it.</p></section>;

  const risks = <section className="dashboard-grid"><article className="panel"><p className="eyebrow">Task graph</p><h3>Cycles</h3>{project.dependencies.cycles.map(cycle => <p className="risk-item" key={cycle.join(":")}>{cycle.join(" → ")}</p>)}{project.dependencies.cycles.length === 0 && <Empty>None. Configured task documents passed graph validation.</Empty>}</article><article className="panel"><p className="eyebrow">Live coordination</p><h3>Collision warnings</h3>{duplicateTaskClaims.map(([id, claims]) => <p className="risk-item" key={id}>Duplicate explicit task label: {id} ({claims.join(", ")})</p>)}{duplicateSessionNames.map(name => <p className="risk-item" key={name}>Duplicate session name: {name}</p>)}{collaboration?.repository.dirty && <p className="risk-item">Current checkout has uncommitted work.</p>}{duplicateTaskClaims.length + duplicateSessionNames.length === 0 && !collaboration?.repository.dirty && <Empty>None detected.</Empty>}</article><article className="panel"><p className="eyebrow">Explicit limits</p><h3>Not claimed</h3><ul className="plain-list"><li>Priority or readiness</li><li>Completion state</li><li>Human presence</li><li>Response waiting or completion</li><li>Dates, duration, or critical path</li><li>Task ownership from session presence</li></ul></article></section>;

  const content: Record<ConsoleViewId, ReactNode> = { overview, tasks: taskTreeView, dependencies: dependencyGraph, collaborators, active: activeWork, session: <PiSessionView />, reviews, risks };
  const changeView = (nextView: ConsoleViewId): void => {
    setView(nextView);
    if (nextView === "session") setInspectorOpen(false);
  };

  return <main className={`console-shell${navigationCollapsed ? " navigation-collapsed" : ""}${inspectorCollapsed ? " inspector-collapsed" : ""}`}><ConsoleNavigation collapsed={navigationCollapsed} onCollapsedChange={setNavigationCollapsed} onViewChange={changeView} riskCount={riskCount} view={view} workspaceLabel={collaboration?.workspace.label ?? "Loopback console"} /><section className={`console-workspace${view === "session" ? " session-workspace" : ""}`}><ConsoleHeader branch={collaboration?.repository.branch ?? "branch unavailable"} head={collaboration?.repository.head.slice(0, 8) ?? "--------"} inspectorOpen={inspectorOpen} onOpenInspector={openInspector} view={view} /><div className="console-content">{content[view]}</div></section>{view !== "session" && <TaskInspector documentStatus={selectedSummary ? documentById.get(selectedSummary.documentId)?.status ?? "Unknown" : "Unknown"} onClose={closeInspector} open={inspectorOpen} selectedId={selectedId} selectedTask={selectedSummary} task={task} />}</main>;
}
