import { createLibrary, defineComponent } from "@openuidev/react-lang";
import { z } from "zod/v4";
import { DependencyGraphView } from "./dependency-graph.js";

const Metric = defineComponent({
  name: "Metric",
  description: "A compact factual label and value from the task snapshot.",
  props: z.object({ label: z.string(), value: z.string() }),
  component: ({ props, bindSource }) => (
    <div className="openui-metric" {...bindSource?.()}>
      <span {...bindSource?.("label")}>{props.label}</span>
      <strong {...bindSource?.("value")}>{props.value}</strong>
    </div>
  ),
});

const TaskPanel = defineComponent({
  name: "TaskPanel",
  description:
    "A project-management panel with a title, concise summary, and plain text items.",
  props: z.object({
    title: z.string(),
    summary: z.string(),
    items: z.array(z.string()),
  }),
  component: ({ props, bindSource }) => (
    <section className="openui-panel" {...bindSource?.()}>
      <h2 {...bindSource?.("title")}>{props.title}</h2>
      <p {...bindSource?.("summary")}>{props.summary}</p>
      <ul {...bindSource?.("items")}>
        {props.items.map((item, index) => (
          <li key={`${index}:${item}`}>{item}</li>
        ))}
      </ul>
    </section>
  ),
});

const DependencyGraph = defineComponent({
  name: "DependencyGraph",
  description:
    "A read-only directed task dependency graph. Links point from prerequisites to dependent tasks.",
  props: z.object({
    tasks: z.array(z.object({
      id: z.string(),
      title: z.string(),
      documentStatus: z.string(),
      value: z.string(),
      downstreamImpact: z.number().int().nonnegative(),
    })),
    links: z.array(z.object({
      prerequisiteId: z.string(),
      dependentId: z.string(),
    })),
  }),
  component: ({ props, bindSource }) => (
    <section className="openui-dependency-graph" {...bindSource?.()}>
      <DependencyGraphView tasks={props.tasks} links={props.links} />
    </section>
  ),
});

const TaskDashboard = defineComponent({
  name: "TaskDashboard",
  description:
    "The root read-only project dashboard composed only from factual metrics and panels.",
  props: z.object({
    title: z.string(),
    summary: z.string(),
    metrics: z.array(Metric.ref),
    panels: z.array(TaskPanel.ref),
    dependencyGraph: z.optional(DependencyGraph.ref),
  }),
  component: ({ props, renderNode, bindSource }) => (
    <main className="openui-dashboard" {...bindSource?.()}>
      <header>
        <p className="eyebrow">Adaptive task view</p>
        <h1 {...bindSource?.("title")}>{props.title}</h1>
        <p {...bindSource?.("summary")}>{props.summary}</p>
      </header>
      <div className="openui-metrics" {...bindSource?.("metrics")}>
        {renderNode(props.metrics)}
      </div>
      <div className="openui-panels" {...bindSource?.("panels")}>
        {renderNode(props.panels)}
      </div>
      {props.dependencyGraph && renderNode(props.dependencyGraph)}
    </main>
  ),
});

export const controlConsoleLibrary = createLibrary({
  id: "projectkoios-control-console-read-only-v1",
  root: "TaskDashboard",
  components: [Metric, TaskPanel, DependencyGraph, TaskDashboard],
});

export const controlConsoleOpenUISystemPrompt = controlConsoleLibrary.prompt({
  preamble:
    "You render a factual, read-only Project Koios task dashboard from the supplied JSON snapshot. " +
    "Return raw OpenUI Lang only. Never invent tasks, completion state, owners, dates, links, or evidence.",
  additionalRules: [
    "Use only TaskDashboard, Metric, TaskPanel, and DependencyGraph.",
    "Represent checked and unchecked task items exactly as supplied.",
    "Do not emit Query, Mutation, actions, URLs, markdown, code fences, or prose outside OpenUI Lang.",
    "Keep every item concise and preserve the source document's meaning.",
    "Omit the optional TaskDashboard dependencyGraph argument when the snapshot does not provide enough task data for a complete graph; never pass null.",
    "Write the TaskDashboard root statement first so streaming can render progressively.",
  ],
  toolCalls: false,
  bindings: false,
  builtinFunctions: false,
  examples: [
    'root = TaskDashboard("Build the console", "Read-only project view", [m1], [p1])\nm1 = Metric("Open items", "3")\np1 = TaskPanel("Next work", "Current decomposition", ["[ ] Parse tasks", "[x] Document boundary"])',
  ],
});
