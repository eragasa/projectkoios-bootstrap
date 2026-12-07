import { readFile, realpath, stat } from "node:fs/promises";
import path from "node:path";
import { getAgentDir } from "@earendil-works/pi-coding-agent";
import { Repository, RepositoryWorktree } from "@projectkoios/tasks/repository/base";
import type { WorkspaceIdentity } from "@projectkoios/core/control/console/contracts/workspace";
import { WORKSPACE_ID_PATTERN, WORKSPACE_PUBLIC_SCHEMA } from "@projectkoios/core/control/console/contracts/workspace";
import type { TaskRepositoryConfig } from "@projectkoios/core/control/console/tasks/repository";
import { z } from "zod/v4";

const WorkspaceIdentityConfigSchema = z.object({
  id: z.string().regex(new RegExp(WORKSPACE_ID_PATTERN, "u")),
  label: z.string().min(1).max(128).refine(
    value => value === value.trim() && !/[\u0000-\u001f\u007f]/u.test(value),
    "workspace label must be bounded display text",
  ),
}).strict();

const ConfigSchema = z.object({
  workspace: WorkspaceIdentityConfigSchema,
  repositoryRoot: z.string().min(1),
  server: z.object({
    host: z.literal("127.0.0.1"),
    port: z.number().int().min(1).max(65_535),
  }),
  web: z.object({
    developmentPort: z.number().int().min(1).max(65_535),
    buildDirectory: z.string().min(1),
  }),
  documents: z.object({
    configurationPath: z.string().min(1),
    maxDocumentBytes: z.number().int().positive(),
    maxDocuments: z.number().int().positive(),
  }),
  openui: z.object({
    maxResponseCharacters: z.number().int().positive(),
    maxRetries: z.number().int().nonnegative(),
  }),
  piSession: z.object({
    maxPromptCharacters: z.number().int().positive(),
    maxEventCharacters: z.number().int().positive(),
    maxTranscriptEntries: z.number().int().positive(),
    maxSessions: z.number().int().positive(),
  }),
});

type FileConfig = z.infer<typeof ConfigSchema>;

const ValidatedWorkspaceSchema = z.object({
  schema: z.literal("projectkoios.bootstrap.validated-workspace:1"),
  identity: z.object({
    schema: z.literal(WORKSPACE_PUBLIC_SCHEMA),
    id: z.string().regex(new RegExp(WORKSPACE_ID_PATTERN, "u")),
    label: z.string().min(1).max(128),
  }).strict(),
  repositoryRoot: z.string().min(1),
  taskConfigurationPath: z.string().min(1),
  taskSourceRoot: z.string().min(1),
  taskOutputRoot: z.string().min(1),
  taskSchemaPath: z.string().min(1),
  piAgentDirectory: z.string().min(1),
  piSessionRoot: z.string().min(1),
  piSessionDirectory: z.string().min(1),
  sharedSpaceRoot: z.string().min(1),
}).strict();

export type ValidatedWorkspace = z.infer<typeof ValidatedWorkspaceSchema>;

export interface WorkspaceRuntimeConfig {
  identity: WorkspaceIdentity;
  repositoryWorktree: RepositoryWorktree;
  piAgentDirectory: string;
  piSessionDirectory: string;
  sharedSpaceRoot: string;
}

export interface ControlConsoleConfig extends Omit<
  FileConfig,
  "repositoryRoot" | "workspace" | "documents"
> {
  configPath: string;
  documents: TaskRepositoryConfig;
  workspace: WorkspaceRuntimeConfig;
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
  // Pi 1.8.0 encodes the resolved cwd this way for its native JSONL directory.
  const safeCwd = `--${path.resolve(cwd).replace(/^[/\\]/u, "").replace(/[/\\:]/gu, "-")}--`;
  return path.join(agentDirectory, "sessions", safeCwd);
}

async function findConfig(start: string): Promise<string> {
  let directory = path.resolve(start);
  while (true) {
    const candidate = path.join(directory, "control-console.config.json");
    try {
      await readFile(candidate);
      return candidate;
    } catch {
      const parent = path.dirname(directory);
      if (parent === directory) throw new Error("control-console.config.json was not found");
      directory = parent;
    }
  }
}

export function parseValidatedWorkspaceValue(source: unknown): ValidatedWorkspace {
  return ValidatedWorkspaceSchema.parse(source);
}

export function parseValidatedWorkspace(source: string): ValidatedWorkspace {
  return parseValidatedWorkspaceValue(JSON.parse(source));
}

function requireExactWorkspace(
  expected: ValidatedWorkspace,
  actual: {
    identity: WorkspaceIdentity;
    repositoryRoot: string;
    taskConfigurationPath: string;
    piAgentDirectory: string;
    piSessionRoot: string;
    piSessionDirectory: string;
    sharedSpaceRoot: string;
  },
): void {
  const checks = [
    expected.identity.schema === actual.identity.schema,
    expected.identity.id === actual.identity.id,
    expected.identity.label === actual.identity.label,
    expected.repositoryRoot === actual.repositoryRoot,
    expected.taskConfigurationPath === actual.taskConfigurationPath,
    expected.piAgentDirectory === actual.piAgentDirectory,
    expected.piSessionRoot === actual.piSessionRoot,
    expected.piSessionDirectory === actual.piSessionDirectory,
    expected.sharedSpaceRoot === actual.sharedSpaceRoot,
  ];
  if (checks.some(matches => !matches)) {
    throw new Error("validated repository workspace does not match configuration");
  }
}

export async function loadControlConsoleConfig(
  start: string,
  requestedPath?: string,
  expectedWorkspace?: ValidatedWorkspace,
): Promise<ControlConsoleConfig> {
  const configPath = requestedPath
    ? path.resolve(start, requestedPath)
    : await findConfig(start);
  const source = await readFile(configPath, "utf8");
  const parsed = ConfigSchema.parse(JSON.parse(source));
  const configDirectory = path.dirname(configPath);
  const repositoryRoot = await realpath(
    path.resolve(configDirectory, parsed.repositoryRoot),
  );
  const repository = new Repository({
    name: path.basename(repositoryRoot),
  });
  const piAgentDirectory = await canonicalOptionalDirectory(
    getAgentDir(),
    "Pi agent root",
  );
  const piSessionRoot = await canonicalOptionalDirectory(
    path.join(piAgentDirectory, "sessions"),
    "Pi session root",
  );
  const piSessionDirectory = await canonicalOptionalDirectory(
    piDefaultSessionDirectory(repositoryRoot, piAgentDirectory),
    "Pi session directory",
  );
  const taskConfigurationPath = await realpath(
    path.resolve(repositoryRoot, parsed.documents.configurationPath),
  );
  const identity: WorkspaceIdentity = {
    schema: WORKSPACE_PUBLIC_SCHEMA,
    id: parsed.workspace.id,
    label: parsed.workspace.label,
  };
  if (expectedWorkspace) {
    requireExactWorkspace(expectedWorkspace, {
      identity,
      repositoryRoot,
      taskConfigurationPath,
      piAgentDirectory,
      piSessionRoot,
      piSessionDirectory,
      sharedSpaceRoot: repositoryRoot,
    });
  }
  return {
    server: parsed.server,
    web: parsed.web,
    documents: {
      ...parsed.documents,
      configurationPath: taskConfigurationPath,
      ...(expectedWorkspace
        ? {
            expectedSourceRoot: expectedWorkspace.taskSourceRoot,
            expectedOutputRoot: expectedWorkspace.taskOutputRoot,
            expectedSchemaPath: expectedWorkspace.taskSchemaPath,
          }
        : {}),
    },
    openui: parsed.openui,
    piSession: parsed.piSession,
    configPath,
    workspace: {
      identity,
      repositoryWorktree: new RepositoryWorktree({
        repository,
        root: repositoryRoot,
      }),
      piAgentDirectory,
      piSessionDirectory,
      sharedSpaceRoot: repositoryRoot,
    },
  };
}
