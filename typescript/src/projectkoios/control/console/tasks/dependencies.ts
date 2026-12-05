import type {
  DevelopmentTask,
  TaskDependencyAnalysis,
  TaskDependencyEdge,
} from "../contracts/tasks.js";

function sorted(values: Iterable<string>): string[] {
  return [...values].sort((left, right) => left.localeCompare(right));
}

function cyclesIn(
  taskIds: readonly string[],
  dependencies: ReadonlyMap<string, readonly string[]>,
): string[][] {
  let index = 0;
  const indices = new Map<string, number>();
  const lowLinks = new Map<string, number>();
  const stack: string[] = [];
  const onStack = new Set<string>();
  const cycles: string[][] = [];

  const visit = (taskId: string): void => {
    indices.set(taskId, index);
    lowLinks.set(taskId, index);
    index += 1;
    stack.push(taskId);
    onStack.add(taskId);
    for (const dependencyId of dependencies.get(taskId) ?? []) {
      if (!indices.has(dependencyId)) {
        visit(dependencyId);
        lowLinks.set(taskId, Math.min(lowLinks.get(taskId)!, lowLinks.get(dependencyId)!));
      } else if (onStack.has(dependencyId)) {
        lowLinks.set(taskId, Math.min(lowLinks.get(taskId)!, indices.get(dependencyId)!));
      }
    }
    if (indices.get(taskId) !== lowLinks.get(taskId)) return;
    const component: string[] = [];
    while (stack.length > 0) {
      const member = stack.pop()!;
      onStack.delete(member);
      component.push(member);
      if (member === taskId) break;
    }
    if (component.length > 1) cycles.push(component.sort());
  };

  for (const taskId of taskIds) if (!indices.has(taskId)) visit(taskId);
  return cycles.sort((left, right) => left[0]!.localeCompare(right[0]!));
}

export function analyzeTaskDependencies(
  tasks: readonly DevelopmentTask[],
  edges: readonly TaskDependencyEdge[],
): TaskDependencyAnalysis {
  const taskIds = sorted(tasks.map(task => task.id));
  const dependencies = new Map(taskIds.map(taskId => [taskId, [] as string[]]));
  const dependents = new Map<string, Set<string>>();
  const indegree = new Map(taskIds.map(taskId => [taskId, 0]));
  for (const edge of edges) {
    dependencies.get(edge.dependentId)?.push(edge.prerequisiteId);
    const downstream = dependents.get(edge.prerequisiteId) ?? new Set<string>();
    downstream.add(edge.dependentId);
    dependents.set(edge.prerequisiteId, downstream);
    indegree.set(edge.dependentId, (indegree.get(edge.dependentId) ?? 0) + 1);
  }
  for (const values of dependencies.values()) values.sort();

  const available = taskIds.filter(taskId => indegree.get(taskId) === 0);
  const topologicalOrder: string[] = [];
  while (available.length > 0) {
    available.sort((left, right) => left.localeCompare(right));
    const taskId = available.shift()!;
    topologicalOrder.push(taskId);
    for (const dependentId of sorted(dependents.get(taskId) ?? [])) {
      const next = (indegree.get(dependentId) ?? 0) - 1;
      indegree.set(dependentId, next);
      if (next === 0) available.push(dependentId);
    }
  }

  const downstreamImpact = (taskId: string): number => {
    const seen = new Set<string>();
    const pending = [...(dependents.get(taskId) ?? [])];
    while (pending.length > 0) {
      const dependentId = pending.pop();
      if (!dependentId || seen.has(dependentId)) continue;
      seen.add(dependentId);
      pending.push(...(dependents.get(dependentId) ?? []));
    }
    return seen.size;
  };

  return {
    cycles: cyclesIn(taskIds, dependencies),
    topologicalOrder,
    states: taskIds.map(taskId => ({ taskId, downstreamImpact: downstreamImpact(taskId) })),
  };
}
