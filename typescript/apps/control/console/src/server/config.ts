import { readFile } from "node:fs/promises";
import path from "node:path";
import { Repository, RepositoryWorktree } from "@projectkoios/tasks/repository/base";
import { z } from "zod/v4";

const ConfigSchema = z.object({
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

export interface ControlConsoleConfig extends Omit<FileConfig, "repositoryRoot"> {
  configPath: string;
  repositoryWorktree: RepositoryWorktree;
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

export async function loadControlConsoleConfig(
  start: string,
  requestedPath?: string,
): Promise<ControlConsoleConfig> {
  const configPath = requestedPath
    ? path.resolve(start, requestedPath)
    : await findConfig(start);
  const source = await readFile(configPath, "utf8");
  const parsed = ConfigSchema.parse(JSON.parse(source));
  const configDirectory = path.dirname(configPath);
  const repositoryRoot = path.resolve(configDirectory, parsed.repositoryRoot);
  const repository = new Repository({
    name: path.basename(repositoryRoot),
  });
  return {
    ...parsed,
    configPath,
    repositoryWorktree: new RepositoryWorktree({
      repository,
      root: repositoryRoot,
    }),
  };
}
