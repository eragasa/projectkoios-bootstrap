import type { TaskProjectSnapshot } from "@projectkoios/core/control/console/contracts/tasks";

export type ProjectTask = TaskProjectSnapshot["tasks"][number];
export type ProjectDependencyEdge = TaskProjectSnapshot["dependencyEdges"][number];
export type TaskTreeNode = { task: ProjectTask; children: TaskTreeNode[] };
export type TaskTreeRow = { node: TaskTreeNode; depth: number };

export function taskRootsByDocument(project: TaskProjectSnapshot): Map<string, TaskTreeNode[]> {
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

export function flattenedTaskRows(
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

export function dependencyLayerByTask(project: TaskProjectSnapshot): Map<string, number> {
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

export function parentByChild(project: TaskProjectSnapshot): Map<string, string> {
  return new Map(project.decompositionEdges.map(edge => [edge.childId, edge.parentId]));
}

export function filteredTaskIds(
  project: TaskProjectSnapshot,
  parents: ReadonlyMap<string, string>,
  query: string,
): Set<string> | undefined {
  const normalized = query.trim().toLowerCase();
  if (!normalized) return undefined;
  const visible = new Set<string>();
  for (const task of project.tasks) {
    if (!`${task.id} ${task.title} ${task.objective} ${task.value ?? ""}`.toLowerCase().includes(normalized)) continue;
    let current: string | undefined = task.id;
    while (current) {
      visible.add(current);
      current = parents.get(current);
    }
  }
  return visible;
}

export function expandedTaskIdsForVisible(
  expandedTaskIds: ReadonlySet<string>,
  parents: ReadonlyMap<string, string>,
  visibleTaskIds: ReadonlySet<string> | undefined,
): ReadonlySet<string> {
  if (!visibleTaskIds) return expandedTaskIds;
  const expanded = new Set(expandedTaskIds);
  for (const id of visibleTaskIds) {
    let parent = parents.get(id);
    while (parent) {
      expanded.add(parent);
      parent = parents.get(parent);
    }
  }
  return expanded;
}
