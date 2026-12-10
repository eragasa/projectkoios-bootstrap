import { readFile, realpath, stat } from "node:fs/promises";
import path from "node:path";
import type { PiBrowserSessionConfig } from "@projectkoios/core/control/console/pi/browser-session";
import type { PiOpenUIConfig } from "@projectkoios/core/control/console/pi/openui-generator";
import type { PythonProxyToolConfiguration } from "@projectkoios/core/control/console/pi/tool-proxy";
import { z } from "zod/v4";

const PEER_CONFIGURATION_SCHEMA_PATH = path.join(
  "specs",
  "json",
  "data-objects",
  "bootstrap",
  "control-console-peer-configuration",
  "schema",
  "v1",
  "schema.json",
);

const PiPeerWorkspaceSchema = z.object({
  schema: z.literal("projectkoios.bootstrap.pi-peer-workspace:1"),
  cwd: z.string().min(1),
  piAgentDirectory: z.string().min(1),
  piSessionDirectory: z.string().min(1),
}).strict();

interface PeerConfigurationRecord {
  schema: "projectkoios.bootstrap.control-console-peer-configuration:1";
  openui: {
    max_response_characters: number;
    max_retries: number;
  };
  pi_session: {
    max_prompt_characters: number;
    max_event_characters: number;
    max_transcript_entries: number;
    max_sessions: number;
  };
  repository_tools: {
    enabled_names: string[];
    max_path_characters: number;
    max_query_characters: number;
    max_search_results: number;
    max_read_lines: number;
    max_git_diff_paths: number;
  };
  tool_callback_timeout_milliseconds: number;
}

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

async function parsePeerConfiguration(
  cwd: string,
  source: unknown,
): Promise<PeerConfigurationRecord> {
  const requestedSchemaPath = path.join(cwd, PEER_CONFIGURATION_SCHEMA_PATH);
  const schemaPath = await realpath(requestedSchemaPath);
  if (schemaPath !== requestedSchemaPath) {
    throw new Error("Pi peer configuration schema is not canonical");
  }
  const schemaSource: unknown = JSON.parse(
    await readFile(schemaPath, { encoding: "utf8" }),
  );
  const schema = z.fromJSONSchema(
    schemaSource as Parameters<typeof z.fromJSONSchema>[0],
  );
  const configuration = schema.parse(source) as PeerConfigurationRecord;
  const enabledNames = configuration.repository_tools.enabled_names;
  if (new Set(enabledNames).size !== enabledNames.length) {
    throw new Error(
      "Pi peer configuration violates generated uniqueItems policy",
    );
  }
  return configuration;
}

export async function parsePeerInitialization(
  workspaceSource: unknown,
  configurationSource: unknown,
): Promise<ControlConsolePeerConfig> {
  const workspace = PiPeerWorkspaceSchema.parse(workspaceSource);
  const cwd = await realpath(workspace.cwd);
  if (cwd !== workspace.cwd) {
    throw new Error("Pi peer cwd is not canonical");
  }
  const configuration = await parsePeerConfiguration(
    cwd,
    configurationSource,
  );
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
    openui: {
      maxResponseCharacters: configuration.openui.max_response_characters,
      maxRetries: configuration.openui.max_retries,
    },
    piSession: {
      maxPromptCharacters: configuration.pi_session.max_prompt_characters,
      maxEventCharacters: configuration.pi_session.max_event_characters,
      maxTranscriptEntries: configuration.pi_session.max_transcript_entries,
      maxSessions: configuration.pi_session.max_sessions,
    },
    tools: configuration.repository_tools.enabled_names,
    repositoryTools: {
      maxPathCharacters: configuration.repository_tools.max_path_characters,
      maxQueryCharacters: configuration.repository_tools.max_query_characters,
      maxSearchResults: configuration.repository_tools.max_search_results,
      maxReadLines: configuration.repository_tools.max_read_lines,
      maxGitDiffPaths: configuration.repository_tools.max_git_diff_paths,
    },
    toolCallbackTimeoutMilliseconds: (
      configuration.tool_callback_timeout_milliseconds
    ),
  };
}
