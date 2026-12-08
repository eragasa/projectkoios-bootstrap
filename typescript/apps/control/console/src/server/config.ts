import { realpath, stat } from "node:fs/promises";
import path from "node:path";
import type { PiBrowserSessionConfig } from "@projectkoios/core/control/console/pi/browser-session";
import type { PiOpenUIConfig } from "@projectkoios/core/control/console/pi/openui-generator";
import type { PythonProxyToolConfiguration } from "@projectkoios/core/control/console/pi/tool-proxy";
import { z } from "zod/v4";

const PiPeerWorkspaceSchema = z.object({
  schema: z.literal("projectkoios.bootstrap.pi-peer-workspace:1"),
  cwd: z.string().min(1),
  piAgentDirectory: z.string().min(1),
  piSessionDirectory: z.string().min(1),
}).strict();

const PeerLimitsSchema = z.object({
  openui: z.object({
    maxResponseCharacters: z.number().int().positive(),
    maxRetries: z.number().int().nonnegative(),
  }).strict(),
  piSession: z.object({
    maxPromptCharacters: z.number().int().positive(),
    maxEventCharacters: z.number().int().positive(),
    maxTranscriptEntries: z.number().int().positive(),
    maxSessions: z.number().int().positive(),
  }).strict(),
  repositoryTools: z.object({
    maxPathCharacters: z.number().int().positive(),
    maxQueryCharacters: z.number().int().positive(),
    maxSearchResults: z.number().int().positive(),
    maxReadLines: z.number().int().positive(),
    maxGitDiffPaths: z.number().int().positive(),
  }).strict(),
}).strict();

const ToolNamesSchema = z.array(
  z.string().regex(/^[a-z][a-z0-9_]{0,63}$/u),
).max(16).refine(names => new Set(names).size === names.length, {
  message: "Pi proxy tool names must be unique",
});

export type PiPeerWorkspace = z.infer<typeof PiPeerWorkspaceSchema>;

export interface ControlConsolePeerConfig {
  workspace: {
    cwd: string;
    piAgentDirectory: string;
    piSessionDirectory: string;
  };
  openui: PiOpenUIConfig;
  piSession: PiBrowserSessionConfig;
  tools: string[];
  repositoryTools: PythonProxyToolConfiguration;
  toolCallbackTimeoutMilliseconds: number;
}

async function canonicalOptionalDirectory(
  requested: string,
  label: string,
): Promise<string> {
  if (!path.isAbsolute(requested)) {
    throw new Error(`${label} must resolve to an absolute path`);
  }
  let candidate = path.resolve(requested);
  const missingParts: string[] = [];
  while (true) {
    try {
      const canonicalParent = await realpath(candidate);
      const canonical = path.join(canonicalParent, ...missingParts);
      if (missingParts.length === 0 && !(await stat(canonical)).isDirectory()) {
        throw new Error(`${label} must be a directory`);
      }
      return canonical;
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
      const parent = path.dirname(candidate);
      if (parent === candidate) throw error;
      missingParts.unshift(path.basename(candidate));
      candidate = parent;
    }
  }
}

function piDefaultSessionDirectory(cwd: string, agentDirectory: string): string {
  const safeCwd = `--${path.resolve(cwd).replace(/^[/\\]/u, "").replace(/[/\\:]/gu, "-")}--`;
  return path.join(agentDirectory, "sessions", safeCwd);
}

export async function parsePeerInitialization(
  workspaceSource: unknown,
  limitsSource: unknown,
  toolsSource: unknown,
  toolCallbackTimeoutSource: unknown,
): Promise<ControlConsolePeerConfig> {
  const workspace = PiPeerWorkspaceSchema.parse(workspaceSource);
  const limits = PeerLimitsSchema.parse(limitsSource);
  const tools = ToolNamesSchema.parse(toolsSource);
  const timeout = z.number().int().min(1).max(600_000).parse(
    toolCallbackTimeoutSource,
  );
  const cwd = await realpath(workspace.cwd);
  if (cwd !== workspace.cwd) {
    throw new Error("Pi peer cwd is not canonical");
  }
  const piAgentDirectory = await canonicalOptionalDirectory(
    workspace.piAgentDirectory,
    "Pi agent root",
  );
  const piSessionDirectory = await canonicalOptionalDirectory(
    workspace.piSessionDirectory,
    "Pi session directory",
  );
  if (
    piAgentDirectory !== workspace.piAgentDirectory ||
    piSessionDirectory !== workspace.piSessionDirectory ||
    piSessionDirectory !== piDefaultSessionDirectory(cwd, piAgentDirectory)
  ) {
    throw new Error("validated repository workspace is inconsistent");
  }
  return {
    workspace: {
      cwd,
      piAgentDirectory,
      piSessionDirectory,
    },
    openui: limits.openui,
    piSession: limits.piSession,
    tools,
    repositoryTools: limits.repositoryTools,
    toolCallbackTimeoutMilliseconds: timeout,
  };
}
