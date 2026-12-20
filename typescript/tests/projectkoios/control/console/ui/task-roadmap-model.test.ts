import { describe, expect, it } from "vitest";
import type { TaskProjectSnapshot } from "../../../../../src/projectkoios/control/console/contracts/tasks.js";
import {
  dependencyLayerByTask,
  expandedTaskIdsForVisible,
  filteredTaskIds,
  flattenedTaskRows,
  parentByChild,
  taskRootsByDocument,
} from "../../../../../src/projectkoios/control/console/ui/tasks/task-roadmap-model.js";

function projectFixture(): TaskProjectSnapshot {
  return {
    tasks: [
      { id: "document#root", taskId: "root", documentId: "document", title: "Root task", objective: "Coordinate work" },
      { id: "document#child", taskId: "child", documentId: "document", title: "Child task", objective: "Build widget" },
      { id: "document#leaf", taskId: "leaf", documentId: "document", title: "Leaf task", objective: "Validate widget", value: "integrity" },
    ],
    decompositionEdges: [
      { parentId: "document#root", childId: "document#child" },
      { parentId: "document#child", childId: "document#leaf" },
    ],
    dependencyEdges: [
      { documentId: "document", prerequisiteId: "document#root", dependentId: "document#child" },
      { documentId: "document", prerequisiteId: "document#child", dependentId: "document#leaf" },
    ],
    dependencies: {
      topologicalOrder: ["document#root", "document#child", "document#leaf"],
    },
  } as unknown as TaskProjectSnapshot;
}

describe("task roadmap display model", () => {
  it("derives hierarchy, filtering ancestors, visible expansion, rows, and layers", () => {
    const project = projectFixture();
    const roots = taskRootsByDocument(project).get("document") ?? [];
    expect(roots.map(root => root.task.id)).toEqual(["document#root"]);
    expect(roots[0]?.children[0]?.children[0]?.task.id).toBe("document#leaf");

    const parents = parentByChild(project);
    const visible = filteredTaskIds(project, parents, "validate widget");
    expect(visible).toEqual(new Set([
      "document#root",
      "document#child",
      "document#leaf",
    ]));

    const expanded = expandedTaskIdsForVisible(new Set(), parents, visible);
    expect(expanded).toEqual(new Set(["document#root", "document#child"]));
    expect(flattenedTaskRows(roots, expanded, visible).map(row => [row.node.task.id, row.depth])).toEqual([
      ["document#root", 0],
      ["document#child", 1],
      ["document#leaf", 2],
    ]);

    expect(dependencyLayerByTask(project)).toEqual(new Map([
      ["document#root", 0],
      ["document#child", 1],
      ["document#leaf", 2],
    ]));
  });
});
