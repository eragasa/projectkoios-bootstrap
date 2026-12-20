import type {
  TaskProjectSnapshot,
  TaskSnapshot,
} from "@projectkoios/core/control/console/contracts/tasks";
import { Badge, Empty } from "./ConsolePrimitives.js";

type ProjectTask = TaskProjectSnapshot["tasks"][number];

function DisclosureList({ title, values }: { title: string; values: string[] }) {
  if (values.length === 0) return null;
  return <details aria-label={title} className="inspector-disclosure"><summary><span>{title}</span><b>{values.length}</b></summary><ul>{values.map(value => <li key={value}>{value}</li>)}</ul></details>;
}

export function TaskInspector({
  documentStatus,
  onClose,
  open,
  selectedId,
  selectedTask,
  task,
}: {
  documentStatus: string;
  onClose: () => void;
  open: boolean;
  selectedId: string | undefined;
  selectedTask: ProjectTask | undefined;
  task: TaskSnapshot | undefined;
}) {
  return <><button aria-hidden={!open} aria-label="Dismiss task details" className={`task-inspector-backdrop${open ? " open" : ""}`} tabIndex={open ? 0 : -1} type="button" onClick={onClose} /><aside aria-label="Task details" className={`task-inspector${open ? " open" : ""}`} id="task-inspector"><header><div><p className="eyebrow">Task node</p><h2>{selectedTask?.title ?? "Select a task"}</h2>{selectedTask && <div className="badge-row"><Badge value={documentStatus} /><Badge value={selectedTask.value ?? "No value"} /><Badge value={selectedTask.estimatedSize ?? "No estimate"} /></div>}</div><button aria-label="Close task details" className="task-inspector-close" type="button" onClick={onClose}>×</button></header>{task ? <><a className="preview-link" href={`/preview.html?task=${encodeURIComponent(task.task.id)}`} target="_blank" rel="noreferrer">Open adaptive preview</a><article className="inspector-objective"><p className="source-path">{task.document.sourcePath}</p><h3>Objective</h3><p>{task.task.objective}</p></article><div className="inspector-disclosures"><DisclosureList title="Inputs" values={task.task.inputs} /><DisclosureList title="Outputs" values={task.task.outputs} /><DisclosureList title="Changes" values={task.task.changes} /><DisclosureList title="Acceptance" values={task.task.acceptance} /><DisclosureList title="Non-goals" values={task.task.nonGoals} />{task.task.sourceBindings.length > 0 && <details aria-label="Requirements sources" className="inspector-disclosure"><summary><span>Requirements sources</span><b>{task.task.sourceBindings.length}</b></summary><div className="inspector-source-list">{task.task.sourceBindings.map(binding => <p key={`${binding.sourceId}:${binding.sourceLabel}`}><code>{binding.sourceId}</code><span>{binding.sourceLabel}</span></p>)}</div></details>}</div></> : selectedId ? <p className="loading-inline">Loading task…</p> : <Empty>No task selected.</Empty>}</aside></>;
}
