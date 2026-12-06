import { execFile } from "node:child_process";
import { access, realpath } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { promisify } from "node:util";
import type { RepositoryWorktree } from "@projectkoios/tasks/repository/base";
import type {
  CollaborationSnapshot,
  PiSessionEvidence,
  RepositoryEvidence,
} from "../contracts/collaboration.js";

const executeFile = promisify(execFile);
const OBSERVER_NAME = "projectkoios-control-console-observer";

interface GitRunResult {
  stdout: string;
  stderr: string;
  code: number | null;
  exitSignal: NodeJS.Signals | null;
  timedOut: boolean;
  aborted: boolean;
  outputLimitExceeded: boolean;
}

interface GitExec {
  run(
    command: "git",
    args: readonly string[],
    options: Readonly<{
      cwd: string;
      timeoutMs: number;
      maxBuffer: number;
    }>,
  ): Promise<GitRunResult>;
}

interface PiGitModule {
  LocalGitExec: new () => GitExec;
  assertGitSucceeded(result: GitRunResult, operation: string): void;
}

let piGitModule: Promise<PiGitModule> | undefined;

function loadPiGit(): Promise<PiGitModule> {
  piGitModule ??= import("@projectkoios/" + "pi-git") as Promise<PiGitModule>;
  return piGitModule;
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
  const piGit = await loadPiGit();
  const git = new piGit.LocalGitExec();
  const options = {
    cwd: repositoryRoot,
    timeoutMs: 3_000,
    maxBuffer: 512 * 1024,
  } as const;
  const [branch, head, status] = await Promise.all([
    git.run("git", ["rev-parse", "--abbrev-ref", "HEAD"], options),
    git.run("git", ["rev-parse", "HEAD"], options),
    git.run("git", ["status", "--porcelain=v1", "-z"], options),
  ]);
  piGit.assertGitSucceeded(branch, "git branch evidence");
  piGit.assertGitSucceeded(head, "git HEAD evidence");
  piGit.assertGitSucceeded(status, "git status evidence");
  return {
    branch: branch.stdout.trim(),
    head: head.stdout.trim(),
    dirty: status.stdout.length > 0,
  };
}

export class CollaborationRepository {
  public constructor(private readonly repositoryWorktree: RepositoryWorktree) {}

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
          cwd: canonicalCwd,
          currentTask: session.name.startsWith(taskPrefix)
            ? session.name.slice(taskPrefix.length)
            : null,
        });
      }
      sessions = matching.sort((left, right) => left.name.localeCompare(right.name));
    } catch (error) {
      sessionEvidence = {
        state: "unavailable",
        reason: error instanceof Error ? error.message : "pi-intercom is unavailable",
      };
    }

    return {
      schema: "projectkoios.control.collaboration:1",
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
