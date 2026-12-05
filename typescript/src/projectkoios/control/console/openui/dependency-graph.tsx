import dagre from "@dagrejs/dagre";
import {
  Background,
  Controls,
  Handle,
  MiniMap,
  Position,
  ReactFlow,
  type Edge,
  type Node,
  type NodeProps,
} from "@xyflow/react";

export interface DependencyGraphTask {
  id: string;
  title: string;
  documentStatus: string;
  value: string;
  downstreamImpact: number;
  selected?: boolean;
}

export interface DependencyGraphLink {
  prerequisiteId: string;
  dependentId: string;
}

export interface DependencyGraphProps {
  tasks: readonly DependencyGraphTask[];
  links: readonly DependencyGraphLink[];
  onSelect?: (taskId: string) => void;
}

interface TaskNodeData extends Record<string, unknown> {
  task: DependencyGraphTask;
}

const nodeWidth = 236;
const nodeHeight = 92;

function TaskNode({ data }: NodeProps<Node<TaskNodeData>>) {
  const task = data.task;
  return (
    <article className={`dependency-node${task.selected ? " selected" : ""}`}>
      <Handle type="target" position={Position.Left} isConnectable={false} />
      <p>{task.value}</p>
      <strong>{task.title}</strong>
      <span>{task.documentStatus} · {task.downstreamImpact} downstream</span>
      <Handle type="source" position={Position.Right} isConnectable={false} />
    </article>
  );
}

const nodeTypes = { task: TaskNode };

export function layoutDependencyGraph(
  tasks: readonly DependencyGraphTask[],
  links: readonly DependencyGraphLink[],
): { nodes: Node<TaskNodeData>[]; edges: Edge[] } {
  const graph = new dagre.graphlib.Graph().setDefaultEdgeLabel(() => ({}));
  graph.setGraph({ rankdir: "LR", ranksep: 90, nodesep: 34, marginx: 24, marginy: 24 });
  for (const task of tasks) graph.setNode(task.id, { width: nodeWidth, height: nodeHeight });
  for (const link of links) graph.setEdge(link.prerequisiteId, link.dependentId);
  dagre.layout(graph);

  const nodes: Node<TaskNodeData>[] = tasks.map(task => {
    const point = graph.node(task.id) as { x: number; y: number };
    return {
      id: task.id,
      type: "task",
      position: { x: point.x - nodeWidth / 2, y: point.y - nodeHeight / 2 },
      data: { task },
      draggable: false,
      selectable: true,
    };
  });
  const edges: Edge[] = links.map(link => ({
    id: `${link.prerequisiteId}->${link.dependentId}`,
    source: link.prerequisiteId,
    target: link.dependentId,
    animated: false,
    className: "dependency-edge",
  }));
  return { nodes, edges };
}

export function DependencyGraphView({ tasks, links, onSelect }: DependencyGraphProps) {
  const { nodes, edges } = layoutDependencyGraph(tasks, links);
  if (tasks.length === 0) return <p className="empty-state">No task records are available.</p>;
  return (
    <div className="dependency-graph" aria-label="Task dependency graph">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable
        fitView
        fitViewOptions={{ padding: 0.15 }}
        minZoom={0.25}
        maxZoom={1.5}
        onNodeClick={(_event, node) => onSelect?.(node.id)}
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={22} size={1} color="#27354a" />
        <MiniMap pannable zoomable nodeColor="#2f6fed" maskColor="rgba(4, 9, 17, .72)" />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}
