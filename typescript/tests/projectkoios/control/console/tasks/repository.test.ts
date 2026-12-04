import { mkdir, rm, symlink, unlink, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { mkdtemp } from "node:fs/promises";
import { describe, expect, it } from "vitest";
import {
  TaskRepository,
  TaskRepositoryError,
  type TaskRepositoryConfig,
} from "../../../../../src/projectkoios/control/console/tasks/repository.js";

const config: TaskRepositoryConfig = {
  slugPattern: "^[a-z0-9][a-z0-9-]{0,127}$",
  maxDocumentBytes: 1024,
  maxSupportingDocuments: 2,
};

async function fixture(): Promise<string> {
  const root = await mkdtemp(path.join(tmpdir(), "koios-console-"));
  await mkdir(path.join(root, "docs", "tasks", "example"), { recursive: true });
  await writeFile(
    path.join(root, "docs", "tasks", "index.md"),
    "# Tasks\n\n## Active\n\n- [ ] [Example](example/)\n",
  );
  await writeFile(
    path.join(root, "docs", "tasks", "example", "index.md"),
    "# Example\n\n- [x] Parsed\n- [ ] Rendered\n\n[Details](details.md)\n",
  );
  await writeFile(
    path.join(root, "docs", "tasks", "example", "details.md"),
    "# Details\n\nSupporting evidence.\n",
  );
  return root;
}

describe("TaskRepository", () => {
  it("derives project and task snapshots from Markdown", async () => {
    const root = await fixture();
    const repository = new TaskRepository(root, config);

    const project = await repository.loadProject();
    expect(project.tasks).toEqual([
      expect.objectContaining({ slug: "example", title: "Example", group: "Active" }),
    ]);

    const task = await repository.loadTask("example");
    expect(task.document.title).toBe("Example");
    expect(task.supportingDocuments.map(document => document.title)).toEqual(["Details"]);
  });

  it("contains malformed Markdown as inert text", async () => {
    const root = await fixture();
    await writeFile(
      path.join(root, "docs", "tasks", "example", "index.md"),
      "# Example\n\n[unfinished link and `code\n",
    );
    const repository = new TaskRepository(root, config);

    const task = await repository.loadTask("example");
    expect(task.document.blocks).toEqual(
      expect.arrayContaining([expect.objectContaining({ type: "paragraph" })]),
    );
  });

  it("rejects invalid slugs", async () => {
    const repository = new TaskRepository(await fixture(), config);
    await expect(repository.loadTask("../outside")).rejects.toThrow(
      new TaskRepositoryError("invalid task slug"),
    );
  });

  it("keeps links outside the task visible without reading them", async () => {
    const root = await fixture();
    await writeFile(path.join(root, "docs", "architecture.md"), "# Architecture\n");
    await writeFile(
      path.join(root, "docs", "tasks", "example", "index.md"),
      "# Example\n\n[Architecture](../../architecture.md)\n",
    );
    const repository = new TaskRepository(root, config);

    await expect(repository.loadTask("example")).resolves.toMatchObject({
      supportingDocuments: [],
    });
  });

  it("rejects a docs/tasks symlink outside the configured repository", async () => {
    const root = await fixture();
    const outside = await mkdtemp(path.join(tmpdir(), "koios-console-outside-"));
    await writeFile(path.join(outside, "index.md"), "# Outside tasks\n");
    await rm(path.join(root, "docs", "tasks"), { recursive: true });
    await symlink(outside, path.join(root, "docs", "tasks"));
    const repository = new TaskRepository(root, config);

    await expect(repository.loadProject()).rejects.toThrow(
      "docs/tasks escapes repository root",
    );
  });

  it("rejects supporting-document symlink escapes", async () => {
    const root = await fixture();
    const outside = path.join(root, "outside.md");
    await writeFile(outside, "# Outside\n");
    const details = path.join(root, "docs", "tasks", "example", "details.md");
    await unlink(details);
    await symlink(outside, details);
    const repository = new TaskRepository(root, config);

    await expect(repository.loadTask("example")).rejects.toThrow(
      "supporting document escapes task directory",
    );
  });

  it("rejects unsupported supporting-document types", async () => {
    const root = await fixture();
    await writeFile(path.join(root, "docs", "tasks", "example", "notes.txt"), "notes");
    await writeFile(
      path.join(root, "docs", "tasks", "example", "index.md"),
      "# Example\n\n[Notes](notes.txt)\n",
    );
    const repository = new TaskRepository(root, config);

    await expect(repository.loadTask("example")).rejects.toThrow(
      "unsupported supporting document type",
    );
  });

  it("enforces configured supporting-document count limits", async () => {
    const root = await fixture();
    const taskRoot = path.join(root, "docs", "tasks", "example");
    await Promise.all(
      ["one.md", "two.md", "three.md"].map(name =>
        writeFile(path.join(taskRoot, name), `# ${name}\n`),
      ),
    );
    await writeFile(
      path.join(taskRoot, "index.md"),
      "# Example\n\n[One](one.md) [Two](two.md) [Three](three.md)\n",
    );
    const repository = new TaskRepository(root, config);

    await expect(repository.loadTask("example")).rejects.toThrow(
      "task has too many supporting documents",
    );
  });

  it("enforces configured document byte limits", async () => {
    const root = await fixture();
    const repository = new TaskRepository(root, { ...config, maxDocumentBytes: 10 });
    await expect(repository.loadProject()).rejects.toThrow("task document exceeds byte limit");
  });
});
