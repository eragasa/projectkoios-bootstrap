import { execFile } from "node:child_process";
import { mkdtemp, mkdir, realpath, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { promisify } from "node:util";
import { afterEach, describe, expect, it } from "vitest";
import {
  collectTaskContextEvidence,
  parseTaskContextWorktrees,
} from "../../../../src/projectkoios/bootstrap/bridge/task-context-evidence.js";

const run = promisify(execFile);
const roots: string[] = [];

afterEach(async () => {
  await Promise.all(roots.splice(0).map(async (root) => await rm(root, { recursive: true, force: true })));
});

describe("task-context evidence", () => {
  it("preserves newline-bearing worktree paths from NUL porcelain", () => {
    expect(
      parseTaskContextWorktrees(
        "worktree /tmp/main\0HEAD abc\0branch refs/heads/main\0\0worktree /tmp/line\npath\0HEAD def\0detached\0\0",
      ),
    ).toEqual([
      { path: "/tmp/main", head: "abc", branch: "main" },
      { path: "/tmp/line\npath", head: "def", branch: null },
    ]);
  });

  it("enforces independent physical, unique, per-file, and file-count limits", async () => {
    const root = await mkdtemp(join(tmpdir(), "projectkoios-task-limits-"));
    const linked = `${root}-linked`;
    roots.push(linked, root);
    await run("git", ["init", "-q", root]);
    await run("git", ["-C", root, "config", "user.name", "Test"]);
    await run("git", ["-C", root, "config", "user.email", "test@example.invalid"]);
    await mkdir(join(root, "docs", "tasks"), { recursive: true });
    await writeFile(join(root, "docs", "tasks", "shared.md"), "same\n");
    await run("git", ["-C", root, "add", "docs/tasks/shared.md"]);
    await run("git", ["-C", root, "commit", "-q", "-m", "Initial"]);
    await run("git", ["-C", root, "branch", "feature"]);
    await run("git", ["-C", root, "worktree", "add", "-q", linked, "feature"]);
    const intercom = await writeIntercom(root);
    const environment = { ...process.env, PROJECTKOIOS_INTERCOM_EXECUTABLE: intercom };

    const repeated = await collectTaskContextEvidence(root, {
      environment,
      limits: {
        maxTaskFileBytes: 5,
        maxTaskFiles: 2,
        maxTaskScanBytes: 10,
        maxUniqueTaskBytes: 5,
      },
    });
    expect(repeated.tasks).toHaveLength(2);

    await expect(collectTaskContextEvidence(root, {
      environment,
      limits: { maxTaskScanBytes: 9 },
    })).rejects.toThrow(/scan exceeds/);
    await expect(collectTaskContextEvidence(root, {
      environment,
      limits: { maxTaskFileBytes: 4 },
    })).rejects.toThrow(/record exceeds/);

    await writeFile(join(linked, "docs", "tasks", "shared.md"), "other\n");
    await expect(collectTaskContextEvidence(root, {
      environment,
      limits: { maxUniqueTaskBytes: 5 },
    })).rejects.toThrow(/unique content exceeds/);

    await writeFile(join(root, "docs", "tasks", "untracked.md"), "u\n");
    await expect(collectTaskContextEvidence(root, {
      environment,
      limits: { maxTaskFiles: 2 },
    })).rejects.toThrow(/file limit/);
  });

  it("collects neutral tracked, untracked, HEAD, and session evidence", async () => {
    const root = await mkdtemp(join(tmpdir(), "projectkoios-task-context-"));
    roots.push(root);
    await run("git", ["init", "-q", root]);
    await run("git", ["-C", root, "config", "user.name", "Test"]);
    await run("git", ["-C", root, "config", "user.email", "test@example.invalid"]);
    await mkdir(join(root, "docs", "tasks"), { recursive: true });
    await writeFile(join(root, "docs", "tasks", "tracked.md"), "tracked\n");
    await writeFile(join(root, ".gitignore"), "docs/tasks/ignored.md\n");
    await run("git", ["-C", root, "add", ".gitignore", "docs/tasks/tracked.md"]);
    await run("git", ["-C", root, "commit", "-q", "-m", "Initial"]);
    await writeFile(join(root, "docs", "tasks", "untracked.md"), "untracked\n");
    await writeFile(join(root, "docs", "tasks", "ignored.md"), "ignored\n");

    const intercom = await writeIntercom(root);
    const evidence = await collectTaskContextEvidence(root, {
      environment: { ...process.env, PROJECTKOIOS_INTERCOM_EXECUTABLE: intercom },
    });
    const canonicalRoot = await realpath(root);

    expect(evidence.repository_root).toBe(canonicalRoot);
    expect(evidence.sessions).toEqual([{ cwd: canonicalRoot, id: "session-1", name: "repo:task", status: "idle" }]);
    expect(evidence.worktrees).toHaveLength(1);
    expect(evidence.tasks.map((task) => [task.path, task.tracked, task.present_at_head])).toEqual([
      ["docs/tasks/tracked.md", true, true],
      ["docs/tasks/untracked.md", false, false],
    ]);
  });
});

async function writeIntercom(root: string): Promise<string> {
  const intercom = join(root, "intercom.mjs");
  await writeFile(
    intercom,
    `process.stdout.write(JSON.stringify({ok:true,sessions:[{cwd:${JSON.stringify(root)},id:"session-1",name:"repo:task",status:"idle"}]}));\n`,
  );
  return intercom;
}
