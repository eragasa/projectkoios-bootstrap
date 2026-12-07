import { createHash } from "node:crypto";
import { mkdir, readFile, symlink, writeFile } from "node:fs/promises";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { Repository, RepositoryWorktree } from "@projectkoios/tasks/repository/base";
import { describe, expect, it } from "vitest";
import {
  TaskRepository,
  type TaskRepositoryConfig,
} from "../../../../../src/projectkoios/control/console/tasks/repository.js";

const config: TaskRepositoryConfig = {
  configurationPath: "specs/json/document-families/configuration.json",
  maxDocumentBytes: 64 * 1024,
  maxDocuments: 8,
};

function repositoryWorktree(root: string): RepositoryWorktree {
  return new RepositoryWorktree({
    repository: new Repository({ name: path.basename(root) }),
    root,
  });
}

async function fixture(): Promise<string> {
  const root = await mkdtemp(path.join(tmpdir(), "koios-console-"));
  const projectRoot = path.resolve(process.cwd(), "..");
  await mkdir(path.join(root, "specs/json/document-families/schema/v0"), { recursive: true });
  await mkdir(path.join(root, "specs/json/tasks/schema/v0"), { recursive: true });
  await mkdir(path.join(root, "docs/tasks"), { recursive: true });
  await writeFile(
    path.join(root, "specs/json/document-families/schema/v0/schema.json"),
    await readFile(path.join(projectRoot, "specs/json/document-families/schema/v0/schema.json")),
  );
  await writeFile(
    path.join(root, "specs/json/tasks/schema/v0/schema.json"),
    await readFile(path.join(projectRoot, "specs/json/tasks/schema/v0/schema.json")),
  );
  await writeFile(
    path.join(root, "specs/json/document-families/configuration.json"),
    JSON.stringify({
      $schema: "https://projectkoios.com/specs/json/document-families/schema/v0/schema.json",
      schema_version: 1,
      families: [{
        name: "Tasks",
        document_type: "tasks",
        source_root: "specs/json/tasks",
        output_root: "docs/tasks",
        schema_path: "specs/json/tasks/schema/v0/schema.json",
      }],
    }),
  );
  const requirement = Buffer.from("Reviewed requirement.\n");
  await writeFile(path.join(root, "requirement.txt"), requirement);
  const output = "Validated output.";
  const input = "Validated output.";
  await writeFile(
    path.join(root, "specs/json/tasks/example.json"),
    JSON.stringify({
      $schema: "https://projectkoios.com/specs/json/tasks/schema/v0/schema.json",
      schema_version: 1,
      document_id: "projectkoios.tasks.example",
      document_version: "0.1.0",
      status: "Draft",
      title: "Example tasks",
      purpose: "Exercise deterministic task mapping.",
      source_materials: [{
        source_id: "requirement-source",
        role: "requirements_source",
        repository_path: "requirement.txt",
        sha256: createHash("sha256").update(requirement).digest("hex"),
        byte_count: requirement.length,
      }],
      tasks: [
        {
          task_id: "example-root",
          title: "Example root",
          objective: "Deliver the example.",
          inputs: ["Reviewed input."],
          outputs: ["Complete example."],
          changes: ["Compose child results."],
          acceptance: ["The example is complete."],
          non_goals: ["Execution authority."],
          value: "reviewability",
          estimated_size: "medium",
          source_bindings: [{ source_id: "requirement-source", source_label: "Example requirement" }],
        },
        {
          task_id: "produce-output",
          title: "Produce output",
          objective: "Produce one declared output.",
          inputs: ["Reviewed input."],
          outputs: [output],
          changes: ["Create the output."],
          acceptance: ["Output exists."],
          non_goals: ["Scheduling."],
          value: "integrity",
          estimated_size: "small",
          source_bindings: [{ source_id: "requirement-source", source_label: "Output requirement" }],
        },
        {
          task_id: "consume-output",
          title: "Consume output",
          objective: "Consume the declared output.",
          inputs: [input],
          outputs: ["Consumed result."],
          changes: ["Use the output."],
          acceptance: ["Input is consumed."],
          non_goals: ["Automatic dispatch."],
          value: "usability",
          estimated_size: "small",
          source_bindings: [{ source_id: "requirement-source", source_label: "Input requirement" }],
        },
      ],
      decomposition_edges: [
        { parent_task_id: "example-root", child_task_id: "produce-output", contribution: "Produces the prerequisite." },
        { parent_task_id: "example-root", child_task_id: "consume-output", contribution: "Consumes the prerequisite." },
      ],
      dependency_edges: [{
        prerequisite_task_id: "produce-output",
        prerequisite_output: output,
        dependent_task_id: "consume-output",
        dependent_input: input,
        rationale: "The consumer requires the producer output.",
      }],
    }),
  );
  return root;
}

describe("TaskRepository", () => {
  it("derives task and dependency snapshots from configured authoritative JSON", async () => {
    const root = await fixture();
    const repository = new TaskRepository(repositoryWorktree(root), config);
    const project = await repository.loadProject();
    expect(project.documents).toEqual([expect.objectContaining({ documentId: "projectkoios.tasks.example", taskCount: 3 })]);
    expect(project.dependencyEdges).toEqual([expect.objectContaining({ prerequisiteTaskId: "produce-output", dependentTaskId: "consume-output" })]);
    expect(project.dependencies.topologicalOrder.indexOf("projectkoios.tasks.example#produce-output"))
      .toBeLessThan(project.dependencies.topologicalOrder.indexOf("projectkoios.tasks.example#consume-output"));

    const task = await repository.loadTask("projectkoios.tasks.example#consume-output");
    expect(task.task.title).toBe("Consume output");
    expect(task.sourceMaterials[0]?.repositoryPath).toBe("requirement.txt");
  });

  it("rejects document roots that differ from the validated workspace", async () => {
    const root = await fixture();
    const repository = new TaskRepository(repositoryWorktree(root), {
      ...config,
      expectedSourceRoot: path.join(root, "different/tasks"),
      expectedOutputRoot: path.join(root, "docs/tasks"),
      expectedSchemaPath: path.join(
        root,
        "specs/json/tasks/schema/v0/schema.json",
      ),
    });

    await expect(repository.loadProject()).rejects.toThrow(
      "Tasks source root does not match the validated workspace",
    );
  });

  it("rejects task sources that do not match the Project Koios schema", async () => {
    const root = await fixture();
    const sourcePath = path.join(root, "specs/json/tasks/example.json");
    const source = JSON.parse(await readFile(sourcePath, "utf8")) as Record<string, unknown>;
    delete source.purpose;
    await writeFile(sourcePath, JSON.stringify(source));
    const repository = new TaskRepository(repositoryWorktree(root), config);
    await expect(repository.loadProject()).rejects.toThrow(
      "task source does not conform to the task schema",
    );
  });

  it("rejects source-material digest mismatches", async () => {
    const root = await fixture();
    await writeFile(path.join(root, "requirement.txt"), "Changed.\n");
    await expect(
      new TaskRepository(repositoryWorktree(root), config).loadProject(),
    ).rejects.toThrow(
      "task source byte_count does not match source",
    );
  });

  it("delegates unary decomposition rejection to the owner task domain", async () => {
    const root = await fixture();
    const sourcePath = path.join(root, "specs/json/tasks/example.json");
    const source = JSON.parse(await readFile(sourcePath, "utf8")) as {
      decomposition_edges: Array<{ parent_task_id: string }>;
    };
    const secondEdge = source.decomposition_edges[1];
    if (!secondEdge) throw new Error("fixture requires a second decomposition edge");
    secondEdge.parent_task_id = "produce-output";
    await writeFile(sourcePath, JSON.stringify(source));

    await expect(
      new TaskRepository(repositoryWorktree(root), config).loadProject(),
    ).rejects.toThrow(
      "each decomposed task must have at least two children",
    );
  });

  it("delegates duplicate endpoint rejection to the owner task domain", async () => {
    const root = await fixture();
    const sourcePath = path.join(root, "specs/json/tasks/example.json");
    const source = JSON.parse(await readFile(sourcePath, "utf8")) as {
      decomposition_edges: Record<string, unknown>[];
    };
    source.decomposition_edges.push({
      ...source.decomposition_edges[0],
      contribution: "Duplicate endpoints with changed prose.",
    });
    await writeFile(sourcePath, JSON.stringify(source));

    await expect(
      new TaskRepository(repositoryWorktree(root), config).loadProject(),
    ).rejects.toThrow(
      "decomposition endpoint pairs must be unique",
    );
  });

  it("delegates duplicate JSON member rejection to the owner validator", async () => {
    const root = await fixture();
    const sourcePath = path.join(root, "specs/json/tasks/example.json");
    const source = await readFile(sourcePath, "utf8");
    await writeFile(
      sourcePath,
      source.replace(
        '"purpose":"Exercise deterministic task mapping."',
        '"purpose":"Exercise deterministic task mapping.","purpose":"Duplicate."',
      ),
    );

    await expect(
      new TaskRepository(repositoryWorktree(root), config).loadProject(),
    ).rejects.toThrow(
      "duplicate JSON member: purpose",
    );
  });

  it("rejects symbolic links in the authoritative task tree", async () => {
    const root = await fixture();
    await writeFile(path.join(root, "outside.json"), "{}\n");
    await symlink(path.join(root, "outside.json"), path.join(root, "specs/json/tasks/linked.json"));
    await expect(
      new TaskRepository(repositoryWorktree(root), config).loadProject(),
    ).rejects.toThrow("task source tree contains a symbolic link");
  });

  it("enforces the configured document count limit", async () => {
    const root = await fixture();
    const repository = new TaskRepository(repositoryWorktree(root), {
      ...config,
      maxDocuments: 0,
    });
    await expect(repository.loadProject()).rejects.toThrow("task catalog exceeds document limit");
  });
});
