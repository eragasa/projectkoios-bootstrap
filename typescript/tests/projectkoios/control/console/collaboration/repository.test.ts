import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { chmod, mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { promisify } from "node:util";
import { Repository, RepositoryWorktree } from "@projectkoios/tasks/repository/base";
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  CollaborationRepository,
  parsePublicIntercomRoster,
} from "../../../../../src/projectkoios/control/console/collaboration/repository.js";

const run = promisify(execFile);
const roots: string[] = [];
const workspace = {
  schema: "projectkoios.control.workspace:1" as const,
  id: "ws_10db79a1fac9422da4c192e5d87954a5",
  label: "Project Koios Bootstrap",
};

afterEach(async () => {
  vi.unstubAllEnvs();
  await Promise.all(
    roots.splice(0).map(async root => await rm(root, { recursive: true, force: true })),
  );
});

function repositoryWorktree(root: string): RepositoryWorktree {
  return new RepositoryWorktree({
    repository: new Repository({ name: path.basename(root) }),
    root,
  });
}

describe("parsePublicIntercomRoster", () => {
  it("accepts the bounded public CLI roster shape", () => {
    expect(parsePublicIntercomRoster(JSON.stringify({
      ok: true,
      sessions: [{
        id: "session-id",
        name: "projectkoios-bootstrap:example",
        model: "provider/model",
        status: "idle",
        cwd: "/repository",
      }],
    }))).toEqual([expect.objectContaining({ id: "session-id", status: "idle" })]);
  });

  it("rejects incomplete session records", () => {
    expect(() => parsePublicIntercomRoster(JSON.stringify({
      ok: true,
      sessions: [{ id: "session-id", cwd: "/repository" }],
    }))).toThrow("pi-intercom returned an invalid session record");
  });
});

describe("CollaborationRepository", () => {
  it("projects matching sessions through opaque workspace identity", async () => {
    const root = await mkdtemp(path.join(tmpdir(), "projectkoios-collaboration-"));
    roots.push(root);
    await run("git", ["init", "-q", "-b", "main", root]);
    await run("git", ["-C", root, "config", "user.name", "Test"]);
    await run("git", ["-C", root, "config", "user.email", "test@example.invalid"]);
    await writeFile(path.join(root, "tracked.txt"), "initial\n");
    await run("git", ["-C", root, "add", "tracked.txt"]);
    await run("git", ["-C", root, "commit", "-q", "-m", "Initial"]);
    const intercom = path.join(root, "pi-intercom-fixture");
    const roster = JSON.stringify({
      ok: true,
      sessions: [{
        id: "session-id",
        name: `${path.basename(root)}:task`,
        model: "provider/model",
        status: "idle",
        cwd: root,
      }],
    });
    await writeFile(intercom, `#!/bin/sh\nprintf '%s' '${roster}'\n`);
    await chmod(intercom, 0o700);
    vi.stubEnv("PI_INTERCOM_BIN", intercom);

    const snapshot = await new CollaborationRepository(
      repositoryWorktree(root),
      workspace,
    ).load();

    expect(snapshot.sessions).toEqual([expect.objectContaining({
      id: "session-id",
      workspaceId: workspace.id,
      currentTask: "task",
    })]);
    expect(snapshot.sessions[0]).not.toHaveProperty("cwd");
    expect(JSON.stringify(snapshot)).not.toContain(root);
  });

  it("isolates Git evidence from inherited Git control variables", async () => {
    const root = await mkdtemp(path.join(tmpdir(), "projectkoios-collaboration-"));
    roots.push(root);
    await run("git", ["init", "-q", "-b", "main", root]);
    await run("git", ["-C", root, "config", "user.name", "Test"]);
    await run("git", ["-C", root, "config", "user.email", "test@example.invalid"]);
    await writeFile(path.join(root, "tracked.txt"), "initial\n");
    await run("git", ["-C", root, "add", "tracked.txt"]);
    await run("git", ["-C", root, "commit", "-q", "-m", "Initial"]);
    const head = (await run("git", ["-C", root, "rev-parse", "HEAD"])).stdout.trim();
    await writeFile(path.join(root, "tracked.txt"), "changed\n");

    const tracePath = path.join(root, "inherited-git-trace");
    vi.stubEnv("PI_INTERCOM_BIN", path.join(root, "missing-intercom"));
    vi.stubEnv("GIT_DIR", path.join(root, "redirected.git"));
    vi.stubEnv("GIT_TRACE", tracePath);
    vi.stubEnv("GIT_LITERAL_PATHSPECS", "1");

    const snapshot = await new CollaborationRepository(
      repositoryWorktree(root),
      workspace,
    ).load();

    expect(snapshot.workspace).toEqual(workspace);
    expect(snapshot.sessionEvidence.state).toBe("unavailable");
    expect(snapshot.repository).toEqual({ branch: "main", head, dirty: true });
    expect(JSON.stringify(snapshot)).not.toContain(root);
    expect(existsSync(tracePath)).toBe(false);
  });
});
