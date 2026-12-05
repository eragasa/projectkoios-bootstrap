import { createHash } from "node:crypto";
import { lstat, readdir, realpath, readFile, stat } from "node:fs/promises";
import path from "node:path";
import { Ajv2020, type ValidateFunction } from "ajv/dist/2020.js";
import type {
  DevelopmentTask,
  TaskDecompositionEdge,
  TaskDependencyEdge,
  TaskDocumentSummary,
  TaskProjectSnapshot,
  TaskSnapshot,
  TaskSourceMaterial,
} from "../contracts/tasks.js";
import { analyzeTaskDependencies } from "./dependencies.js";

export interface TaskRepositoryConfig {
  configurationPath: string;
  maxDocumentBytes: number;
  maxDocuments: number;
}

interface DocumentFamilyConfig {
  name: string;
  document_type: string;
  source_root: string;
  output_root: string;
  schema_path: string;
}

interface RawTaskSourceMaterial {
  source_id: string;
  role: "requirements_source";
  repository_path: string;
  sha256: string;
  byte_count: number;
}

interface RawTaskSourceBinding {
  source_id: string;
  source_label: string;
}

interface RawDevelopmentTask {
  task_id: string;
  title: string;
  objective: string;
  inputs: string[];
  outputs: string[];
  changes: string[];
  acceptance: string[];
  non_goals: string[];
  value: string | null;
  estimated_size: string | null;
  source_bindings: RawTaskSourceBinding[];
}

interface RawDecompositionEdge {
  parent_task_id: string;
  child_task_id: string;
  contribution: string;
}

interface RawDependencyEdge {
  prerequisite_task_id: string;
  prerequisite_output: string;
  dependent_task_id: string;
  dependent_input: string;
  rationale: string;
}

interface RawTaskDocument {
  $schema: string;
  schema_version: number;
  document_id: string;
  document_version: string;
  status: string;
  title: string;
  purpose: string;
  source_materials: RawTaskSourceMaterial[];
  tasks: RawDevelopmentTask[];
  decomposition_edges: RawDecompositionEdge[];
  dependency_edges: RawDependencyEdge[];
}

interface LoadedDocument {
  summary: TaskDocumentSummary;
  sourceMaterials: TaskSourceMaterial[];
  tasks: DevelopmentTask[];
  decompositionEdges: TaskDecompositionEdge[];
  dependencyEdges: TaskDependencyEdge[];
}

export class TaskRepositoryError extends Error {}

function isInside(parent: string, child: string): boolean {
  const relative = path.relative(parent, child);
  return relative === "" || (!relative.startsWith("..") && !path.isAbsolute(relative));
}

function qualified(documentId: string, taskId: string): string {
  return `${documentId}#${taskId}`;
}

function validationMessage(label: string, validate: ValidateFunction): string {
  const detail = validate.errors?.map(error => `${error.instancePath || "/"} ${error.message}`).join("; ");
  return `${label} is invalid${detail ? `: ${detail}` : ""}`;
}

function assertUnique(values: readonly string[], label: string): void {
  if (new Set(values).size !== values.length) throw new TaskRepositoryError(`${label} must be unique`);
}

function assertAcyclic(nodes: readonly string[], edges: readonly [string, string][], label: string): void {
  const dependencies = new Map(nodes.map(node => [node, [] as string[]]));
  for (const [from, to] of edges) dependencies.get(to)?.push(from);
  const visiting = new Set<string>();
  const visited = new Set<string>();
  const visit = (node: string): void => {
    if (visiting.has(node)) throw new TaskRepositoryError(`${label} contains a cycle`);
    if (visited.has(node)) return;
    visiting.add(node);
    for (const dependency of dependencies.get(node) ?? []) visit(dependency);
    visiting.delete(node);
    visited.add(node);
  };
  for (const node of nodes) visit(node);
}

export class TaskRepository {
  private readonly repositoryRoot: string;

  public constructor(
    repositoryRoot: string,
    private readonly config: TaskRepositoryConfig,
  ) {
    this.repositoryRoot = path.resolve(repositoryRoot);
  }

  public async loadProject(): Promise<TaskProjectSnapshot> {
    const documents = await this.loadDocuments();
    const tasks = documents.flatMap(document => document.tasks);
    const decompositionEdges = documents.flatMap(document => document.decompositionEdges);
    const dependencyEdges = documents.flatMap(document => document.dependencyEdges);
    return {
      schema: "projectkoios.control.task-project:2",
      documents: documents.map(document => document.summary),
      tasks,
      decompositionEdges,
      dependencyEdges,
      dependencies: analyzeTaskDependencies(tasks, dependencyEdges),
    };
  }

  public async loadTask(id: string): Promise<TaskSnapshot> {
    const documents = await this.loadDocuments();
    for (const document of documents) {
      const task = document.tasks.find(candidate => candidate.id === id);
      if (!task) continue;
      return {
        schema: "projectkoios.control.task:2",
        document: document.summary,
        task,
        sourceMaterials: document.sourceMaterials,
        decompositionEdges: document.decompositionEdges.filter(
          edge => edge.parentId === id || edge.childId === id,
        ),
        dependencyEdges: document.dependencyEdges.filter(
          edge => edge.prerequisiteId === id || edge.dependentId === id,
        ),
      };
    }
    throw new TaskRepositoryError("task does not exist");
  }

  private async loadDocuments(): Promise<LoadedDocument[]> {
    const repositoryRoot = await realpath(this.repositoryRoot);
    const configurationPath = await this.containedFile(
      repositoryRoot,
      path.resolve(repositoryRoot, this.config.configurationPath),
      "document-family configuration",
    );
    const configuration = JSON.parse(await readFile(configurationPath, "utf8")) as {
      families?: DocumentFamilyConfig[];
    };
    const configurationSchemaPath = path.join(
      path.dirname(configurationPath),
      "schema",
      "v0",
      "schema.json",
    );
    const configurationSchema = JSON.parse(
      await readFile(
        await this.containedFile(repositoryRoot, configurationSchemaPath, "configuration schema"),
        "utf8",
      ),
    ) as object;
    const ajv = new Ajv2020({ allErrors: true, strict: false });
    const validateConfiguration = ajv.compile(configurationSchema);
    if (!validateConfiguration(configuration)) {
      throw new TaskRepositoryError(validationMessage("document-family configuration", validateConfiguration));
    }
    const family = configuration.families?.find(candidate => candidate.name === "Tasks");
    if (!family || family.document_type !== "tasks") {
      throw new TaskRepositoryError("Tasks document family is not configured");
    }

    const sourceRoot = await realpath(path.join(repositoryRoot, family.source_root)).catch(() => {
      throw new TaskRepositoryError("Tasks source root does not exist");
    });
    if (!isInside(repositoryRoot, sourceRoot)) throw new TaskRepositoryError("Tasks source root escapes repository");
    const schemaPath = await this.containedFile(
      repositoryRoot,
      path.join(repositoryRoot, family.schema_path),
      "Tasks schema",
    );
    const taskSchema = JSON.parse(await readFile(schemaPath, "utf8")) as object;
    const validateTask = new Ajv2020({ allErrors: true, strict: false }).compile(taskSchema);
    const sourcePaths = await this.jsonSources(sourceRoot, schemaPath);
    const documents: LoadedDocument[] = [];
    for (const sourcePath of sourcePaths) {
      const metadata = await stat(sourcePath);
      if (metadata.size > this.config.maxDocumentBytes) {
        throw new TaskRepositoryError("task document exceeds byte limit");
      }
      const source = JSON.parse(await readFile(sourcePath, "utf8")) as RawTaskDocument;
      if (!validateTask(source)) {
        throw new TaskRepositoryError(validationMessage("task document", validateTask));
      }
      documents.push(await this.projectDocument(repositoryRoot, family, sourcePath, source));
    }
    return documents.sort((left, right) => left.summary.documentId.localeCompare(right.summary.documentId));
  }

  private async projectDocument(
    repositoryRoot: string,
    family: DocumentFamilyConfig,
    sourcePath: string,
    source: RawTaskDocument,
  ): Promise<LoadedDocument> {
    const sourceRelative = path.relative(repositoryRoot, sourcePath).split(path.sep).join("/");
    const familyRelative = path.relative(path.join(repositoryRoot, family.source_root), sourcePath);
    const outputPath = path
      .join(family.output_root, familyRelative.replace(/\.json$/u, ".md"))
      .split(path.sep)
      .join("/");
    const documentId = source.document_id;
    const taskIds = source.tasks.map(task => task.task_id);
    assertUnique(taskIds, "task IDs");
    const taskById = new Map(source.tasks.map(task => [task.task_id, task]));
    const sourceIds = source.source_materials.map(material => material.source_id);
    assertUnique(sourceIds, "source IDs");
    const sourceIdSet = new Set(sourceIds);

    const sourceMaterials: TaskSourceMaterial[] = [];
    for (const material of source.source_materials) {
      const materialPath = await this.containedFile(
        repositoryRoot,
        path.join(repositoryRoot, material.repository_path),
        "task source material",
      );
      const bytes = await readFile(materialPath);
      if (bytes.length !== material.byte_count) throw new TaskRepositoryError("task source byte count does not match");
      if (createHash("sha256").update(bytes).digest("hex") !== material.sha256) {
        throw new TaskRepositoryError("task source digest does not match");
      }
      sourceMaterials.push({
        sourceId: material.source_id,
        role: material.role,
        repositoryPath: material.repository_path,
        sha256: material.sha256,
        byteCount: material.byte_count,
      });
    }

    const tasks: DevelopmentTask[] = source.tasks.map(task => {
      for (const binding of task.source_bindings) {
        if (!sourceIdSet.has(binding.source_id)) throw new TaskRepositoryError("task source binding is unresolved");
      }
      return {
        id: qualified(documentId, task.task_id),
        documentId,
        taskId: task.task_id,
        title: task.title,
        objective: task.objective,
        inputs: task.inputs,
        outputs: task.outputs,
        changes: task.changes,
        acceptance: task.acceptance,
        nonGoals: task.non_goals,
        value: task.value,
        estimatedSize: task.estimated_size,
        sourceBindings: task.source_bindings.map(binding => ({
          sourceId: binding.source_id,
          sourceLabel: binding.source_label,
        })),
        sourcePath: sourceRelative,
      };
    });

    const decompositionEdges: TaskDecompositionEdge[] = source.decomposition_edges.map(edge => {
      if (!taskById.has(edge.parent_task_id) || !taskById.has(edge.child_task_id)) {
        throw new TaskRepositoryError("decomposition edge endpoint is unresolved");
      }
      return {
        documentId,
        parentTaskId: edge.parent_task_id,
        childTaskId: edge.child_task_id,
        parentId: qualified(documentId, edge.parent_task_id),
        childId: qualified(documentId, edge.child_task_id),
        contribution: edge.contribution,
      };
    });
    assertAcyclic(
      taskIds,
      decompositionEdges.map(edge => [edge.parentTaskId, edge.childTaskId]),
      "task decomposition",
    );
    const childIds = new Set(decompositionEdges.map(edge => edge.childTaskId));
    const roots = taskIds.filter(taskId => !childIds.has(taskId));
    if (roots.length !== 1) throw new TaskRepositoryError("task decomposition must have one root");
    const reachable = new Set<string>();
    const pending = [roots[0]!];
    while (pending.length > 0) {
      const taskId = pending.pop()!;
      if (reachable.has(taskId)) continue;
      reachable.add(taskId);
      pending.push(...decompositionEdges.filter(edge => edge.parentTaskId === taskId).map(edge => edge.childTaskId));
    }
    if (reachable.size !== taskIds.length) throw new TaskRepositoryError("task decomposition has unreachable tasks");

    const dependencyEdges: TaskDependencyEdge[] = source.dependency_edges.map(edge => {
      const prerequisite = taskById.get(edge.prerequisite_task_id);
      const dependent = taskById.get(edge.dependent_task_id);
      if (!prerequisite || !dependent) throw new TaskRepositoryError("dependency edge endpoint is unresolved");
      if (!prerequisite.outputs.includes(edge.prerequisite_output)) {
        throw new TaskRepositoryError("dependency output is not declared by prerequisite");
      }
      if (!dependent.inputs.includes(edge.dependent_input)) {
        throw new TaskRepositoryError("dependency input is not declared by dependent");
      }
      return {
        documentId,
        prerequisiteTaskId: edge.prerequisite_task_id,
        prerequisiteId: qualified(documentId, edge.prerequisite_task_id),
        prerequisiteOutput: edge.prerequisite_output,
        dependentTaskId: edge.dependent_task_id,
        dependentId: qualified(documentId, edge.dependent_task_id),
        dependentInput: edge.dependent_input,
        rationale: edge.rationale,
      };
    });
    assertAcyclic(
      taskIds,
      dependencyEdges.map(edge => [edge.prerequisiteTaskId, edge.dependentTaskId]),
      "task dependencies",
    );

    return {
      summary: {
        documentId,
        documentVersion: source.document_version,
        status: source.status,
        title: source.title,
        purpose: source.purpose,
        sourcePath: sourceRelative,
        outputPath,
        taskCount: tasks.length,
      },
      sourceMaterials,
      tasks,
      decompositionEdges,
      dependencyEdges,
    };
  }

  private async jsonSources(sourceRoot: string, schemaPath: string): Promise<string[]> {
    const sources: string[] = [];
    const visit = async (directory: string): Promise<void> => {
      for (const entry of await readdir(directory, { withFileTypes: true })) {
        if (entry.name.startsWith(".")) continue;
        if (entry.isSymbolicLink()) throw new TaskRepositoryError("task source tree contains a symbolic link");
        const candidate = path.join(directory, entry.name);
        if (entry.isDirectory()) await visit(candidate);
        else if (entry.isFile() && entry.name.endsWith(".json") && path.resolve(candidate) !== path.resolve(schemaPath)) {
          sources.push(candidate);
          if (sources.length > this.config.maxDocuments) throw new TaskRepositoryError("task catalog exceeds document limit");
        }
      }
    };
    await visit(sourceRoot);
    return sources.sort((left, right) => left.localeCompare(right));
  }

  private async containedFile(repositoryRoot: string, requestedPath: string, label: string): Promise<string> {
    const requestedMetadata = await lstat(requestedPath).catch(() => {
      throw new TaskRepositoryError(`${label} does not exist`);
    });
    if (requestedMetadata.isSymbolicLink()) throw new TaskRepositoryError(`${label} must not be a symbolic link`);
    const canonical = await realpath(requestedPath);
    if (!isInside(repositoryRoot, canonical)) throw new TaskRepositoryError(`${label} escapes repository`);
    const metadata = await stat(canonical);
    if (!metadata.isFile()) throw new TaskRepositoryError(`${label} is not a file`);
    return canonical;
  }
}
