import { useEffect, useMemo, useRef } from "react";
import type { TaskProjectSnapshot } from "@projectkoios/core/control/console/contracts/tasks";
import { Empty } from "../components/ConsolePrimitives.js";
import {
  dependencyLayerByTask,
  expandedTaskIdsForVisible,
  filteredTaskIds,
  flattenedTaskRows,
  parentByChild,
  taskRootsByDocument,
  type ProjectDependencyEdge,
  type TaskTreeNode,
  type TaskTreeRow,
} from "./task-roadmap-model.js";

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

export function TaskRoadmapView({
  expandedTaskIds,
  onQueryChange,
  onSelect,
  onToggle,
  project,
  query,
  selectedId,
}: {
  expandedTaskIds: ReadonlySet<string>;
  onQueryChange: (query: string) => void;
  onSelect: (id: string) => void;
  onToggle: (id: string) => void;
  project: TaskProjectSnapshot;
  query: string;
  selectedId: string | undefined;
}) {
  const rootsByDocument = useMemo(() => taskRootsByDocument(project), [project]);
  const parents = useMemo(() => parentByChild(project), [project]);
  const dependencyLayers = useMemo(() => dependencyLayerByTask(project), [project]);
  const visibleTaskIds = useMemo(
    () => filteredTaskIds(project, parents, query),
    [parents, project, query],
  );
  const displayedExpandedTaskIds = useMemo(
    () => expandedTaskIdsForVisible(expandedTaskIds, parents, visibleTaskIds),
    [expandedTaskIds, parents, visibleTaskIds],
  );

  return <section className="panel task-tree-panel"><div className="task-tree-toolbar"><div><p className="eyebrow">Configured Tasks family</p><h3>Task dependency roadmap</h3><small>Dependency layers, not dates or durations</small></div><input value={query} onChange={event => onQueryChange(event.target.value)} placeholder="Filter tasks" aria-label="Filter tasks" /></div>{project.documents.map(document => {
    const roots = rootsByDocument.get(document.documentId) ?? [];
    if (roots.length === 0 || (visibleTaskIds && !roots.some(root => visibleTaskIds.has(root.task.id)))) return null;
    const rows = flattenedTaskRows(roots, displayedExpandedTaskIds, visibleTaskIds);
    const documentEdges = project.dependencyEdges.filter(edge => edge.documentId === document.documentId);
    return <section className="task-tree-document" key={document.documentId}><header><div><strong>{document.title}</strong><small>{document.documentId}</small></div><span>{document.taskCount} tasks · {documentEdges.length} dependencies</span></header><div className="task-roadmap-grid"><div className="task-roadmap-tree"><div className="task-roadmap-label">Task hierarchy</div><div aria-label={`${document.title} task hierarchy`} role="tree">{roots.map(root => <TaskTreeNodeView depth={0} expandedIds={displayedExpandedTaskIds} key={root.task.id} node={root} onSelect={onSelect} onToggle={onToggle} selectedId={selectedId} visibleIds={visibleTaskIds} />)}</div></div><DependencyRoadmap documentTitle={document.title} edges={documentEdges} layerByTask={dependencyLayers} onSelect={onSelect} rows={rows} selectedId={selectedId} /></div></section>;
  })}{visibleTaskIds?.size === 0 && <Empty>No tasks match this filter.</Empty>}</section>;
}
