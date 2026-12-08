import path from "node:path";
import { getAgentDir } from "@earendil-works/pi-coding-agent";
import { describe, expect, it } from "vitest";
import { parsePeerInitialization } from "../../src/server/config.js";

function workspace() {
  const repositoryRoot = path.resolve(process.cwd(), "../../../..");
  const piAgentDirectory = path.resolve(getAgentDir());
  const safeCwd = `--${repositoryRoot.replace(/^[/\\]/u, "").replace(/[/\\:]/gu, "-")}--`;
  const piSessionDirectory = path.join(
    piAgentDirectory,
    "sessions",
    safeCwd,
  );
  return {
    schema: "projectkoios.bootstrap.pi-peer-workspace:1",
    cwd: repositoryRoot,
    piAgentDirectory,
    piSessionDirectory,
  };
}

const limits = {
  openui: { maxResponseCharacters: 100_000, maxRetries: 1 },
  piSession: {
    maxPromptCharacters: 20_000,
    maxEventCharacters: 100_000,
    maxTranscriptEntries: 500,
    maxSessions: 100,
  },
  repositoryTools: {
    maxPathCharacters: 1_024,
    maxQueryCharacters: 256,
    maxSearchResults: 100,
    maxReadLines: 1_000,
    maxGitDiffPaths: 16,
  },
};

describe("parsePeerInitialization", () => {
  it("accepts only the Python-validated Pi peer scope", async () => {
    const parsed = await parsePeerInitialization(
      workspace(),
      limits,
      ["projectkoios_workspace"],
      5_000,
    );

    expect(parsed.workspace.cwd).toBe(workspace().cwd);
    expect(parsed.tools).toEqual(["projectkoios_workspace"]);
    expect(parsed.toolCallbackTimeoutMilliseconds).toBe(5_000);
  });

  it("rejects an inconsistent Pi session directory", async () => {
    const supplied = workspace();
    supplied.piSessionDirectory = path.join(
      supplied.piAgentDirectory,
      "sessions",
      "--different--",
    );

    await expect(
      parsePeerInitialization(
        supplied,
        limits,
        ["projectkoios_workspace"],
        5_000,
      ),
    ).rejects.toThrow("inconsistent");
  });

  it("rejects duplicate tools and unsupported initialization fields", async () => {
    await expect(
      parsePeerInitialization(
        workspace(),
        limits,
        ["projectkoios_workspace", "projectkoios_workspace"],
        5_000,
      ),
    ).rejects.toThrow("unique");
    await expect(
      parsePeerInitialization(
        { ...workspace(), taskSourceRoot: "/tmp/escape" },
        limits,
        [],
        5_000,
      ),
    ).rejects.toThrow();
  });
});
