import { writeFile } from "node:fs/promises";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { loadControlConsoleConfig } from "../../src/server/config.js";

describe("loadControlConsoleConfig", () => {
  it("resolves repository paths relative to the config file", async () => {
    const config = await loadControlConsoleConfig(process.cwd());
    expect(config.repositoryWorktree.root).toBe(path.resolve(process.cwd(), "../../../.."));
    expect(config.repositoryWorktree.repository.name).toBe("projectkoios-bootstrap");
    expect(config.piSession.maxPromptCharacters).toBe(20_000);
  });

  it("rejects non-loopback server configuration", async () => {
    const directory = await mkdtemp(path.join(tmpdir(), "koios-console-config-"));
    const configPath = path.join(directory, "control-console.config.json");
    await writeFile(
      configPath,
      JSON.stringify({
        repositoryRoot: ".",
        server: { host: "0.0.0.0", port: 4320 },
        web: { developmentPort: 5174, buildDirectory: "dist/web" },
        documents: {
          configurationPath: "specs/json/document-families/configuration.json",
          maxDocumentBytes: 1024,
          maxDocuments: 2,
        },
        openui: { maxResponseCharacters: 1000, maxRetries: 0 },
      }),
    );

    await expect(loadControlConsoleConfig(directory)).rejects.toThrow();
  });
});
