import { type Static, Type } from "typebox";

export const TaskSourceMaterialSchema = Type.Object({
  sourceId: Type.String(),
  role: Type.Literal("requirements_source"),
  repositoryPath: Type.String(),
  sha256: Type.String(),
  byteCount: Type.Integer({ minimum: 0, maximum: 9_007_199_254_740_991 }),
});

export const TaskSourceBindingSchema = Type.Object({
  sourceId: Type.String(),
  sourceLabel: Type.String(),
});

export const DevelopmentTaskSchema = Type.Object({
  id: Type.String(),
  documentId: Type.String(),
  taskId: Type.String(),
  title: Type.String(),
  objective: Type.String(),
  inputs: Type.Array(Type.String()),
  outputs: Type.Array(Type.String()),
  changes: Type.Array(Type.String()),
  acceptance: Type.Array(Type.String()),
  nonGoals: Type.Array(Type.String()),
  value: Type.Union([Type.String(), Type.Null()]),
  estimatedSize: Type.Union([Type.String(), Type.Null()]),
  sourceBindings: Type.Array(TaskSourceBindingSchema),
  sourcePath: Type.String(),
});

export const TaskDocumentSummarySchema = Type.Object({
  documentId: Type.String(),
  documentVersion: Type.String(),
  status: Type.String(),
  title: Type.String(),
  purpose: Type.String(),
  sourcePath: Type.String(),
  outputPath: Type.String(),
  taskCount: Type.Integer({ minimum: 1 }),
});

export const TaskDecompositionEdgeSchema = Type.Object({
  documentId: Type.String(),
  parentTaskId: Type.String(),
  childTaskId: Type.String(),
  parentId: Type.String(),
  childId: Type.String(),
  contribution: Type.String(),
});

export const TaskDependencyEdgeSchema = Type.Object({
  documentId: Type.String(),
  prerequisiteTaskId: Type.String(),
  prerequisiteId: Type.String(),
  prerequisiteOutput: Type.String(),
  dependentTaskId: Type.String(),
  dependentId: Type.String(),
  dependentInput: Type.String(),
  rationale: Type.String(),
});

export const TaskGraphStateSchema = Type.Object({
  taskId: Type.String(),
  downstreamImpact: Type.Integer({ minimum: 0 }),
});

export const TaskDependencyAnalysisSchema = Type.Object({
  cycles: Type.Array(Type.Array(Type.String())),
  topologicalOrder: Type.Array(Type.String()),
  states: Type.Array(TaskGraphStateSchema),
});

export const TaskProjectSnapshotSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.task-project:2"),
  documents: Type.Array(TaskDocumentSummarySchema),
  tasks: Type.Array(DevelopmentTaskSchema),
  decompositionEdges: Type.Array(TaskDecompositionEdgeSchema),
  dependencyEdges: Type.Array(TaskDependencyEdgeSchema),
  dependencies: TaskDependencyAnalysisSchema,
});

export const TaskSnapshotSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.task:2"),
  document: TaskDocumentSummarySchema,
  task: DevelopmentTaskSchema,
  sourceMaterials: Type.Array(TaskSourceMaterialSchema),
  decompositionEdges: Type.Array(TaskDecompositionEdgeSchema),
  dependencyEdges: Type.Array(TaskDependencyEdgeSchema),
});

export const EditableDevelopmentTaskSchema = Type.Object({
  title: Type.String(),
  objective: Type.String(),
  inputs: Type.Array(Type.String()),
  outputs: Type.Array(Type.String()),
  changes: Type.Array(Type.String()),
  acceptance: Type.Array(Type.String()),
  nonGoals: Type.Array(Type.String()),
  value: Type.Union([Type.String(), Type.Null()]),
  estimatedSize: Type.Union([Type.String(), Type.Null()]),
  sourceBindings: Type.Array(TaskSourceBindingSchema),
});

export const TaskEditSnapshotSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.task-edit:1"),
  taskId: Type.String(),
  sourceDigest: Type.String(),
  task: EditableDevelopmentTaskSchema,
});

export const TaskGitStatusSchema = Type.Object({
  path: Type.String(),
  code: Type.String(),
});

export const TaskGitReviewSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.task-git-review:1"),
  paths: Type.Array(Type.String()),
  status: Type.Array(TaskGitStatusSchema),
  diff: Type.String(),
  diffTruncated: Type.Boolean(),
  sourceSha256: Type.String(),
  outputSha256: Type.String(),
});

export const TaskEditResultSchema = Type.Object({
  schema: Type.Literal("projectkoios.control.task-edit-result:1"),
  changed: Type.Boolean(),
  sourceDigest: Type.String(),
  task: TaskSnapshotSchema,
  git: TaskGitReviewSchema,
});

export type TaskSourceMaterial = Static<typeof TaskSourceMaterialSchema>;
export type TaskSourceBinding = Static<typeof TaskSourceBindingSchema>;
export type DevelopmentTask = Static<typeof DevelopmentTaskSchema>;
export type TaskDocumentSummary = Static<typeof TaskDocumentSummarySchema>;
export type TaskDecompositionEdge = Static<typeof TaskDecompositionEdgeSchema>;
export type TaskDependencyEdge = Static<typeof TaskDependencyEdgeSchema>;
export type TaskGraphState = Static<typeof TaskGraphStateSchema>;
export type TaskDependencyAnalysis = Static<typeof TaskDependencyAnalysisSchema>;
export type TaskProjectSnapshot = Static<typeof TaskProjectSnapshotSchema>;
export type TaskSnapshot = Static<typeof TaskSnapshotSchema>;
export type EditableDevelopmentTask = Static<typeof EditableDevelopmentTaskSchema>;
export type TaskEditSnapshot = Static<typeof TaskEditSnapshotSchema>;
export type TaskGitStatus = Static<typeof TaskGitStatusSchema>;
export type TaskGitReview = Static<typeof TaskGitReviewSchema>;
export type TaskEditResult = Static<typeof TaskEditResultSchema>;
