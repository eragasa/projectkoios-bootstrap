import { writeFile } from "node:fs/promises";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { SessionManager } from "@earendil-works/pi-coding-agent";
import { afterEach, describe, expect, it, vi } from "vitest";
import { loadControlConsoleConfig } from "../../src/server/config.js";

describe("loadControlConsoleConfig", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("resolves repository paths relative to the config file", async () => {
    const config = await loadControlConsoleConfig(process.cwd());
    expect(config.workspace.repositoryWorktree.root).toBe(
      path.resolve(process.cwd(), "../../../.."),
    );
    expect(config.workspace.repositoryWorktree.repository.name).toBe(
      "projectkoios-bootstrap",
    );
    expect(config.workspace.identity).toEqual({
      schema: "projectkoios.control.workspace:1",
      id: "ws_10db79a1fac9422da4c192e5d87954a5",
      label: "Project Koios Bootstrap",
    });
    expect(config.workspace.piSessionDirectory).toBe(
      SessionManager.create(
        config.workspace.repositoryWorktree.root,
      ).getSessionDir(),
    );
    expect(config.workspace.sharedSpaceRoot).toBe(
      config.workspace.repositoryWorktree.root,
    );
    expect(config.piSession.maxPromptCharacters).toBe(20_000);
  });

  it("requires the Python-validated workspace to match", async () => {
    const initial = await loadControlConsoleConfig(process.cwd());
    const root = initial.workspace.repositoryWorktree.root;
    const expected = {
      schema: "projectkoios.bootstrap.validated-workspace:1" as const,
      identity: initial.workspace.identity,
      repositoryRoot: root,
      taskConfigurationPath: path.join(
        root,
        "specs/json/document-families/configuration.json",
      ),
      taskSourceRoot: path.join(root, "specs/json/tasks"),
      taskOutputRoot: path.join(root, "docs/tasks"),
      taskSchemaPath: path.join(
        root,
        "specs/json/tasks/schema/v0/schema.json",
      ),
      piAgentDirectory: initial.workspace.piAgentDirectory,
      piSessionRoot: path.dirname(initial.workspace.piSessionDirectory),
      piSessionDirectory: initial.workspace.piSessionDirectory,
      sharedSpaceRoot: root,
    };

    const validated = await loadControlConsoleConfig(
      process.cwd(),
      undefined,
      expected,
    );
    expect(validated.workspace.repositoryWorktree.root).toBe(
      expected.repositoryRoot,
    );
    await expect(
      loadControlConsoleConfig(process.cwd(), undefined, {
        ...expected,
        identity: { ...expected.identity, label: "Changed" },
      }),
    ).rejects.toThrow(
      "validated repository workspace does not match configuration",
    );
  });

  it("rejects a relative Pi agent directory", async () => {
    vi.stubEnv("PI_CODING_AGENT_DIR", "relative/pi-agent");

    await expect(loadControlConsoleConfig(process.cwd())).rejects.toThrow(
      "Pi agent root must resolve to an absolute path",
    );
  });

  it("rejects non-loopback server configuration", async () => {
    const directory = await mkdtemp(path.join(tmpdir(), "koios-console-config-"));
    const configPath = path.join(directory, "control-console.config.json");
    await writeFile(
      configPath,
      JSON.stringify({
        workspace: {
          id: "ws_10db79a1fac9422da4c192e5d87954a5",
          label: "Project Koios Bootstrap",
        },
        repositoryRoot: ".",
        server: { host: "0.0.0.0", port: 4320 },
        web: { developmentPort: 5174, buildDirectory: "dist/web" },
        documents: {
          configurationPath: "specs/json/document-families/configuration.json",
          maxDocumentBytes: 1024,
          maxDocuments: 2,
          maxDiffBytes: 2048,
        },
        openui: { maxResponseCharacters: 1000, maxRetries: 0 },
        piSession: {
          maxPromptCharacters: 100,
          maxEventCharacters: 100,
          maxTranscriptEntries: 10,
          maxSessions: 10,
        },
      }),
    );

    await expect(loadControlConsoleConfig(directory)).rejects.toThrow();
  });

  it("rejects a path-derived workspace identifier", async () => {
    const directory = await mkdtemp(path.join(tmpdir(), "koios-console-config-"));
    const configPath = path.join(directory, "control-console.config.json");
    await writeFile(
      configPath,
      JSON.stringify({
        workspace: { id: "/repository", label: "Repository" },
        repositoryRoot: ".",
        server: { host: "127.0.0.1", port: 4320 },
        web: { developmentPort: 5174, buildDirectory: "dist/web" },
        documents: {
          configurationPath: "specs/json/document-families/configuration.json",
          maxDocumentBytes: 1024,
          maxDocuments: 2,
          maxDiffBytes: 2048,
        },
        openui: { maxResponseCharacters: 1000, maxRetries: 0 },
        piSession: {
          maxPromptCharacters: 100,
          maxEventCharacters: 100,
          maxTranscriptEntries: 10,
          maxSessions: 10,
        },
      }),
    );

    await expect(loadControlConsoleConfig(directory)).rejects.toThrow();
  });
});
