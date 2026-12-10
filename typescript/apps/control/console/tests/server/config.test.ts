import { readFileSync } from "node:fs";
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

const configuration = JSON.parse(readFileSync(
  path.resolve(
    process.cwd(),
    "../../../../specs/json/bridge/control-console-peer-configuration-v1.json",
  ),
  "utf8",
)) as Record<string, unknown>;

describe("parsePeerInitialization", () => {
  it("accepts only the Python-validated Pi peer scope", async () => {
    const parsed = await parsePeerInitialization(
      workspace(),
      configuration,
    );

    expect(parsed.workspace.cwd).toBe(workspace().cwd);
    expect(parsed.tools).toEqual([
      "projectkoios_workspace",
      "projectkoios_read_file",
      "projectkoios_search",
      "projectkoios_edit_file",
      "projectkoios_write_file",
      "projectkoios_git_status",
      "projectkoios_git_diff",
    ]);
    expect(parsed.toolCallbackTimeoutMilliseconds).toBe(30_000);
  });

  it("rejects an inconsistent Pi session directory", async () => {
    const supplied = workspace();
    supplied.piSessionDirectory = path.join(
      supplied.piAgentDirectory,
      "sessions",
      "--different--",
    );

    await expect(
      parsePeerInitialization(supplied, configuration),
    ).rejects.toThrow("inconsistent");
  });

  it("rejects the wrong peer-configuration schema", async () => {
    await expect(
      parsePeerInitialization(workspace(), {
        ...configuration,
        schema: "projectkoios.bootstrap.control-console-peer-configuration:2",
      }),
    ).rejects.toThrow();
  });

  it("rejects duplicate tools and unsupported initialization fields", async () => {
    await expect(
      parsePeerInitialization(workspace(), {
        ...configuration,
        repository_tools: {
          ...(configuration.repository_tools as Record<string, unknown>),
          enabled_names: [
            "projectkoios_workspace",
            "projectkoios_workspace",
          ],
        },
      }),
    ).rejects.toThrow();
    await expect(
      parsePeerInitialization(workspace(), {
        ...configuration,
        repository_tools: {
          ...(configuration.repository_tools as Record<string, unknown>),
          enabled_names: ["projectkoios_shell"],
        },
      }),
    ).rejects.toThrow();
    await expect(
      parsePeerInitialization(workspace(), {
        ...configuration,
        repository_tools: {
          ...(configuration.repository_tools as Record<string, unknown>),
          max_path_characters: 0,
        },
      }),
    ).rejects.toThrow();
    await expect(
      parsePeerInitialization(workspace(), {
        ...configuration,
        unsupported: true,
      }),
    ).rejects.toThrow();
    await expect(
      parsePeerInitialization(
        { ...workspace(), taskSourceRoot: "/tmp/escape" },
        configuration,
      ),
    ).rejects.toThrow();
  });
});
