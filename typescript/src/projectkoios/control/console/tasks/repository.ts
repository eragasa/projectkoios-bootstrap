import { lstat, readdir, realpath, readFile, stat } from "node:fs/promises";
import path from "node:path";
import type { RepositoryWorktree } from "@projectkoios/tasks/repository/base";
import {
  type DevelopmentTask as DomainDevelopmentTask,
  type TasksDocumentIndex as DomainTasksDocumentIndex,
} from "@projectkoios/tasks/docs";
import { TasksDocumentValidator } from "@projectkoios/tasks/docs/validator";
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
  expectedSourceRoot?: string;
  expectedOutputRoot?: string;
  expectedSchemaPath?: string;
}

interface DocumentFamilyConfig {
  name: string;
  document_type: string;
  source_root: string;
  output_root: string;
  schema_path: string;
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
  const detail = validate.errors
    ?.map(error => `${error.instancePath || "/"} ${error.message}`)
    .join("; ");
  return `${label} is invalid${detail ? `: ${detail}` : ""}`;
}

export class TaskRepository {
  public constructor(
    private readonly repositoryWorktree: RepositoryWorktree,
    private readonly config: TaskRepositoryConfig,
  ) {}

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
    const repositoryRoot = await realpath(this.repositoryWorktree.root);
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
        await this.containedFile(
          repositoryRoot,
          configurationSchemaPath,
          "configuration schema",
        ),
        "utf8",
      ),
    ) as object;
    const validateConfiguration = new Ajv2020({ allErrors: true, strict: false }).compile(
      configurationSchema,
    );
    if (!validateConfiguration(configuration)) {
      throw new TaskRepositoryError(
        validationMessage("document-family configuration", validateConfiguration),
      );
    }
    const family = configuration.families?.find(candidate => candidate.name === "Tasks");
    if (!family || family.document_type !== "tasks") {
      throw new TaskRepositoryError("Tasks document family is not configured");
    }

    const sourceRoot = await realpath(path.join(repositoryRoot, family.source_root)).catch(() => {
      throw new TaskRepositoryError("Tasks source root does not exist");
    });
    if (!isInside(repositoryRoot, sourceRoot)) {
      throw new TaskRepositoryError("Tasks source root escapes repository");
    }
    if (
      this.config.expectedSourceRoot !== undefined &&
      sourceRoot !== this.config.expectedSourceRoot
    ) {
      throw new TaskRepositoryError(
        "Tasks source root does not match the validated workspace",
      );
    }
    const outputRoot = await realpath(
      path.join(repositoryRoot, family.output_root),
    ).catch(() => {
      throw new TaskRepositoryError("Tasks output root does not exist");
    });
    if (!isInside(repositoryRoot, outputRoot)) {
      throw new TaskRepositoryError("Tasks output root escapes repository");
    }
    if (
      this.config.expectedOutputRoot !== undefined &&
      outputRoot !== this.config.expectedOutputRoot
    ) {
      throw new TaskRepositoryError(
        "Tasks output root does not match the validated workspace",
      );
    }
    const schemaPath = await this.containedFile(
      repositoryRoot,
      path.join(repositoryRoot, family.schema_path),
      "Tasks schema",
    );
    if (
      this.config.expectedSchemaPath !== undefined &&
      schemaPath !== this.config.expectedSchemaPath
    ) {
      throw new TaskRepositoryError(
        "Tasks schema does not match the validated workspace",
      );
    }
    const sourcePaths = await this.jsonSources(sourceRoot, schemaPath);
    const documents: LoadedDocument[] = [];
    for (const sourcePath of sourcePaths) {
      const metadata = await stat(sourcePath);
      if (metadata.size > this.config.maxDocumentBytes) {
        throw new TaskRepositoryError("task document exceeds byte limit");
      }
      const document = await this.validatedDocument(
        repositoryRoot,
        schemaPath,
        sourcePath,
      );
      documents.push(this.mapDocument(repositoryRoot, family, sourcePath, document));
    }
    return documents.sort((left, right) =>
      left.summary.documentId.localeCompare(right.summary.documentId),
    );
  }

  private async validatedDocument(
    repositoryRoot: string,
    schemaPath: string,
    sourcePath: string,
  ): Promise<DomainTasksDocumentIndex> {
    try {
      const validated = await new TasksDocumentValidator({
        repositoryRoot,
        schemaPath,
        sourcePath,
      }).validate();
      return validated.document;
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : "task document validation failed";
      throw new TaskRepositoryError(message);
    }
  }

  private mapDocument(
    repositoryRoot: string,
    family: DocumentFamilyConfig,
    sourcePath: string,
    source: DomainTasksDocumentIndex,
  ): LoadedDocument {
    const sourceRelative = path.relative(repositoryRoot, sourcePath).split(path.sep).join("/");
    const familyRelative = path.relative(path.join(repositoryRoot, family.source_root), sourcePath);
    const outputPath = path
      .join(family.output_root, familyRelative.replace(/\.json$/u, ".md"))
      .split(path.sep)
      .join("/");
    const documentId = source.documentId;
    const sourceMaterials: TaskSourceMaterial[] = source.sourceMaterials.map(material => ({
      sourceId: material.sourceId,
      role: "requirements_source",
      repositoryPath: material.repositoryPath,
      sha256: material.sha256,
      byteCount: material.byteCount,
    }));
    const tasks = source.tasks.map(task =>
      this.mapTask(documentId, sourceRelative, task),
    );
    const decompositionEdges: TaskDecompositionEdge[] = source.decompositionEdges.map(edge => ({
      documentId,
      parentTaskId: edge.parentTaskId,
      childTaskId: edge.childTaskId,
      parentId: qualified(documentId, edge.parentTaskId),
      childId: qualified(documentId, edge.childTaskId),
      contribution: edge.contribution,
    }));
    const dependencyEdges: TaskDependencyEdge[] = source.dependencyEdges.map(edge => ({
      documentId,
      prerequisiteTaskId: edge.prerequisiteTaskId,
      prerequisiteId: qualified(documentId, edge.prerequisiteTaskId),
      prerequisiteOutput: edge.prerequisiteOutput,
      dependentTaskId: edge.dependentTaskId,
      dependentId: qualified(documentId, edge.dependentTaskId),
      dependentInput: edge.dependentInput,
      rationale: edge.rationale,
    }));

    return {
      summary: {
        documentId,
        documentVersion: source.documentVersion,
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

  private mapTask(
    documentId: string,
    sourcePath: string,
    task: DomainDevelopmentTask,
  ): DevelopmentTask {
    return {
      id: qualified(documentId, task.taskId),
      documentId,
      taskId: task.taskId,
      title: task.title,
      objective: task.objective,
      inputs: [...task.inputs],
      outputs: [...task.outputs],
      changes: [...task.changes],
      acceptance: [...task.acceptance],
      nonGoals: [...task.nonGoals],
      value: task.value,
      estimatedSize: task.estimatedSize,
      sourceBindings: task.sourceBindings.map(binding => ({
        sourceId: binding.sourceId,
        sourceLabel: binding.sourceLabel,
      })),
      sourcePath,
    };
  }

  private async jsonSources(sourceRoot: string, schemaPath: string): Promise<string[]> {
    const sources: string[] = [];
    const visit = async (directory: string): Promise<void> => {
      for (const entry of await readdir(directory, { withFileTypes: true })) {
        if (entry.name.startsWith(".")) continue;
        if (entry.isSymbolicLink()) {
          throw new TaskRepositoryError("task source tree contains a symbolic link");
        }
        const candidate = path.join(directory, entry.name);
        if (entry.isDirectory()) await visit(candidate);
        else if (
          entry.isFile()
          && entry.name.endsWith(".json")
          && path.resolve(candidate) !== path.resolve(schemaPath)
        ) {
          sources.push(candidate);
          if (sources.length > this.config.maxDocuments) {
            throw new TaskRepositoryError("task catalog exceeds document limit");
          }
        }
      }
    };
    await visit(sourceRoot);
    return sources.sort((left, right) => left.localeCompare(right));
  }

  private async containedFile(
    repositoryRoot: string,
    requestedPath: string,
    label: string,
  ): Promise<string> {
    const requestedMetadata = await lstat(requestedPath).catch(() => {
      throw new TaskRepositoryError(`${label} does not exist`);
    });
    if (requestedMetadata.isSymbolicLink()) {
      throw new TaskRepositoryError(`${label} must not be a symbolic link`);
    }
    const canonical = await realpath(requestedPath);
    if (!isInside(repositoryRoot, canonical)) {
      throw new TaskRepositoryError(`${label} escapes repository`);
    }
    const metadata = await stat(canonical);
    if (!metadata.isFile()) throw new TaskRepositoryError(`${label} is not a file`);
    return canonical;
  }
}
