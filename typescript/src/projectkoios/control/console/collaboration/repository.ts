import { execFile } from "node:child_process";
import { access, realpath } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { promisify } from "node:util";
import type { RepositoryWorktree } from "@projectkoios/tasks/repository/base";
import type { WorkspaceIdentity } from "../contracts/workspace.js";
import type {
  CollaborationSnapshot,
  PiSessionEvidence,
  RepositoryEvidence,
} from "../contracts/collaboration.js";

const executeFile = promisify(execFile);
const OBSERVER_NAME = "projectkoios-control-console-observer";
const NULL_DEVICE = process.platform === "win32" ? "NUL" : "/dev/null";
const SAFE_GIT_ARGUMENTS = [
  "--no-pager",
  "-c",
  "core.fsmonitor=false",
  "-c",
  `core.hooksPath=${NULL_DEVICE}`,
] as const;

function gitEnvironment(): NodeJS.ProcessEnv {
  const environment = { ...process.env };
  for (const key of Object.keys(environment)) {
    if (key.startsWith("GIT_")) delete environment[key];
  }
  return {
    ...environment,
    LANG: "C",
    LC_ALL: "C",
    GIT_CONFIG_GLOBAL: NULL_DEVICE,
    GIT_CONFIG_NOSYSTEM: "1",
    GIT_CONFIG_COUNT: "0",
    GIT_ATTR_NOSYSTEM: "1",
    GIT_TERMINAL_PROMPT: "0",
    GCM_INTERACTIVE: "never",
    GIT_PAGER: "cat",
    PAGER: "cat",
    GIT_OPTIONAL_LOCKS: "0",
  };
}

export interface PublicIntercomSession {
  id: string;
  name: string;
  model: string;
  status: string;
  cwd: string;
}

function isPublicIntercomSession(value: unknown): value is PublicIntercomSession {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Partial<PublicIntercomSession>;
  return (
    typeof candidate.id === "string" &&
    typeof candidate.name === "string" &&
    typeof candidate.model === "string" &&
    typeof candidate.status === "string" &&
    typeof candidate.cwd === "string"
  );
}

export function parsePublicIntercomRoster(output: string): PublicIntercomSession[] {
  const parsed = JSON.parse(output) as { ok?: unknown; sessions?: unknown };
  if (parsed.ok !== true || !Array.isArray(parsed.sessions)) {
    throw new Error("pi-intercom returned an invalid roster envelope");
  }
  if (!parsed.sessions.every(isPublicIntercomSession)) {
    throw new Error("pi-intercom returned an invalid session record");
  }
  return parsed.sessions;
}

async function commandCandidates(): Promise<string[]> {
  const configured = process.env.PI_INTERCOM_BIN?.trim();
  if (configured) return [configured];
  const managed = path.join(os.homedir(), ".pi", "agent", "npm", "node_modules", ".bin", "pi-intercom");
  const candidates = ["pi-intercom"];
  if (await access(managed).then(() => true).catch(() => false)) candidates.push(managed);
  return candidates;
}

async function runIntercomList(): Promise<PublicIntercomSession[]> {
  let finalError: unknown;
  for (const command of await commandCandidates()) {
    try {
      const { stdout } = await executeFile(
        command,
        ["list", "--json", "--name", OBSERVER_NAME],
        { timeout: 3_000, maxBuffer: 512 * 1024, encoding: "utf8" },
      );
      return parsePublicIntercomRoster(stdout);
    } catch (error) {
      finalError = error;
    }
  }
  throw finalError instanceof Error ? finalError : new Error("pi-intercom is unavailable");
}

async function repositoryEvidence(repositoryRoot: string): Promise<RepositoryEvidence> {
  const options = {
    timeout: 3_000,
    maxBuffer: 512 * 1024,
    encoding: "utf8" as const,
    env: gitEnvironment(),
  };
  const [branch, head, status] = await Promise.all([
    executeFile(
      "git",
      [...SAFE_GIT_ARGUMENTS, "-C", repositoryRoot, "rev-parse", "--abbrev-ref", "HEAD"],
      options,
    ),
    executeFile(
      "git",
      [...SAFE_GIT_ARGUMENTS, "-C", repositoryRoot, "rev-parse", "HEAD"],
      options,
    ),
    executeFile(
      "git",
      [...SAFE_GIT_ARGUMENTS, "-C", repositoryRoot, "status", "--porcelain=v1", "-z"],
      options,
    ),
  ]);
  return {
    branch: branch.stdout.trim(),
    head: head.stdout.trim(),
    dirty: status.stdout.length > 0,
  };
}

export class CollaborationRepository {
  public constructor(
    private readonly repositoryWorktree: RepositoryWorktree,
    private readonly workspace: WorkspaceIdentity,
  ) {}

  public async load(): Promise<CollaborationSnapshot> {
    const canonicalRoot = await realpath(this.repositoryWorktree.root);
    let sessions: PiSessionEvidence[] = [];
    let sessionEvidence: CollaborationSnapshot["sessionEvidence"] = { state: "available" };
    try {
      const roster = await runIntercomList();
      const repositoryName = this.repositoryWorktree.repository.name;
      const matching: PiSessionEvidence[] = [];
      for (const session of roster) {
        if (session.name === OBSERVER_NAME) continue;
        const canonicalCwd = await realpath(session.cwd).catch(() => undefined);
        if (canonicalCwd !== canonicalRoot) continue;
        const taskPrefix = `${repositoryName}:`;
        matching.push({
          type: "pi-session",
          id: session.id,
          name: session.name,
          model: session.model,
          status: session.status,
          workspaceId: this.workspace.id,
          currentTask: session.name.startsWith(taskPrefix)
            ? session.name.slice(taskPrefix.length)
            : null,
        });
      }
      sessions = matching.sort((left, right) => left.name.localeCompare(right.name));
    } catch {
      sessionEvidence = {
        state: "unavailable",
        reason: "pi-intercom is unavailable",
      };
    }

    return {
      schema: "projectkoios.control.collaboration:2",
      workspace: this.workspace,
      humans: [
        {
          type: "human",
          id: "projectkoios-operator",
          name: "Project Koios operator",
          responsibility: "Authorization, reviewed task records, and final technical decisions",
          presence: "not-inferred",
        },
      ],
      sessions,
      sessionEvidence,
      repository: await repositoryEvidence(canonicalRoot),
    };
  }
}
