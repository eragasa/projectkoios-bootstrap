import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { constants } from "node:fs";
import { lstat, open, realpath, stat } from "node:fs/promises";
import { homedir } from "node:os";
import { isAbsolute, relative, resolve } from "node:path";

const MAX_TASK_FILES = 10_000;
const MAX_TASK_FILE_BYTES = 4 * 1024 * 1024;
const MAX_TASK_SCAN_BYTES = 32 * 1024 * 1024;
const MAX_UNIQUE_TASK_BYTES = 4 * 1024 * 1024;
const MAX_GIT_INVENTORY_BYTES = 32 * 1024 * 1024;
const MAX_INTERCOM_BYTES = 4 * 1024 * 1024;
const INTERCOM_TIMEOUT_MS = 10_000;
const GIT_TIMEOUT_MS = 15_000;

export interface TaskContextWorktreeEvidence {
  branch: string | null;
  exists: boolean;
  head: string;
  path: string;
}

export interface TaskContextTaskEvidence {
  branch: string | null;
  head: string;
  path: string;
  present_at_head: boolean;
  sha256: string;
  tracked: boolean;
  worktree: string;
}

export interface TaskContextSessionEvidence {
  cwd: string;
  id: string;
  name: string;
  status: string;
}

export interface TaskContextEvidence {
  repository_root: string;
  sessions: TaskContextSessionEvidence[];
  tasks: TaskContextTaskEvidence[];
  worktrees: TaskContextWorktreeEvidence[];
}

export interface TaskContextEvidenceLimits {
  maxTaskFileBytes: number;
  maxTaskFiles: number;
  maxTaskScanBytes: number;
  maxUniqueTaskBytes: number;
}

const DEFAULT_LIMITS: TaskContextEvidenceLimits = {
  maxTaskFileBytes: MAX_TASK_FILE_BYTES,
  maxTaskFiles: MAX_TASK_FILES,
  maxTaskScanBytes: MAX_TASK_SCAN_BYTES,
  maxUniqueTaskBytes: MAX_UNIQUE_TASK_BYTES,
};

interface RawWorktree {
  path: string;
  head: string | null;
  branch: string | null;
}

interface GitResult {
  command: string;
  exitCode: number | null;
  signal: NodeJS.Signals | null;
  stderr: string;
  stdout: string;
  termination: string;
}

interface GitExec {
  run(
    command: "git",
    args: readonly string[],
    options: { cwd: string; signal?: AbortSignal; timeoutMs?: number },
  ): Promise<GitResult>;
}

interface PiGitModule {
  LocalGitExec: new () => GitExec;
  assertGitSucceeded(result: GitResult, operation: string): void;
  inventory(
    git: GitExec,
    cwd: string,
    prefix: string,
    options: { maxBuffer: number; signal?: AbortSignal },
  ): Promise<{ files: Array<{ inHead: boolean; path: string; tracked: boolean }> }>;
  repositoryRoot(git: GitExec, cwd: string): Promise<string | null>;
}

let piGitModule: Promise<PiGitModule> | undefined;

export async function collectTaskContextEvidence(
  repositoryRootInput: string,
  options: {
    environment?: NodeJS.ProcessEnv;
    git?: GitExec;
    limits?: Partial<TaskContextEvidenceLimits>;
    signal?: AbortSignal;
  } = {},
): Promise<TaskContextEvidence> {
  if (!isAbsolute(repositoryRootInput)) throw new Error("repository root must be absolute");
  const canonicalInput = await realpath(repositoryRootInput);
  const limits = normalizedLimits(options.limits);
  const piGit = await loadPiGit();
  const git = options.git ?? new piGit.LocalGitExec();
  const reportedRoot = await piGit.repositoryRoot(git, canonicalInput);
  if (reportedRoot === null || (await realpath(reportedRoot)) !== canonicalInput) {
    throw new Error("repository root must be the exact Git worktree top level");
  }

  options.signal?.throwIfAborted();
  const worktrees = await collectWorktrees(piGit, git, canonicalInput, options.signal);
  const tasks = await collectTasks(piGit, git, worktrees, limits, options.signal);
  const sessions = await collectSessions(options.environment ?? process.env, options.signal);
  return {
    repository_root: canonicalInput,
    sessions,
    tasks,
    worktrees,
  };
}

async function collectWorktrees(
  piGit: PiGitModule,
  git: GitExec,
  repositoryRootValue: string,
  signal?: AbortSignal,
): Promise<TaskContextWorktreeEvidence[]> {
  const result = await git.run("git", ["worktree", "list", "--porcelain", "-z"], {
    cwd: repositoryRootValue,
    timeoutMs: GIT_TIMEOUT_MS,
    ...(signal === undefined ? {} : { signal }),
  });
  piGit.assertGitSucceeded(result, "git worktree listing");
  const raw = parseWorktrees(result.stdout);
  const seen = new Set<string>();
  const records: TaskContextWorktreeEvidence[] = [];
  for (const item of raw) {
    if (!isAbsolute(item.path) || item.head === null || item.head === "") {
      throw new Error("Git returned incomplete worktree evidence");
    }
    const unresolvedPath = resolve(item.path);
    const exists = await isDirectory(unresolvedPath);
    const path = exists ? await realpath(unresolvedPath) : unresolvedPath;
    if (seen.has(path)) throw new Error("Git returned a duplicate worktree path");
    seen.add(path);
    records.push({ branch: item.branch, exists, head: item.head, path });
  }
  return records.sort((left, right) => compareText(left.path, right.path));
}

export function parseTaskContextWorktrees(raw: string): RawWorktree[] {
  return parseWorktrees(raw);
}

function parseWorktrees(raw: string): RawWorktree[] {
  const records: RawWorktree[] = [];
  let current: RawWorktree | null = null;
  const flush = () => {
    if (current !== null) records.push(current);
    current = null;
  };
  for (const field of raw.split("\0")) {
    if (field === "") {
      flush();
      continue;
    }
    const separator = field.indexOf(" ");
    const key = separator < 0 ? field : field.slice(0, separator);
    const value = separator < 0 ? "" : field.slice(separator + 1);
    if (key === "worktree") {
      if (current !== null) throw new Error("Git returned malformed worktree evidence");
      current = { path: value, head: null, branch: null };
    } else if (current === null) {
      throw new Error("Git returned malformed worktree evidence");
    } else if (key === "HEAD") {
      current.head = value;
    } else if (key === "branch") {
      current.branch = value.replace(/^refs\/heads\//, "");
    }
  }
  flush();
  return records;
}

async function collectTasks(
  piGit: PiGitModule,
  git: GitExec,
  worktrees: readonly TaskContextWorktreeEvidence[],
  limits: TaskContextEvidenceLimits,
  signal?: AbortSignal,
): Promise<TaskContextTaskEvidence[]> {
  const records: TaskContextTaskEvidence[] = [];
  const uniqueContents = new Set<string>();
  let totalFiles = 0;
  let scannedBytes = 0;
  let uniqueBytes = 0;

  for (const worktree of worktrees) {
    signal?.throwIfAborted();
    if (!worktree.exists) continue;
    const files = await piGit.inventory(git, worktree.path, "docs/tasks", {
      maxBuffer: MAX_GIT_INVENTORY_BYTES,
      ...(signal === undefined ? {} : { signal }),
    });
    for (const item of files.files) {
      if (!item.path.endsWith(".md")) continue;
      const absolute = resolve(worktree.path, item.path);
      const escaped = relative(worktree.path, absolute);
      if (escaped === "" || escaped === ".." || escaped.startsWith(`..${process.platform === "win32" ? "\\" : "/"}`)) {
        throw new Error("Git inventory escaped its worktree");
      }
      let metadata;
      try {
        metadata = await lstat(absolute);
      } catch (error) {
        if (isErrno(error, "ENOENT")) continue;
        throw error;
      }
      if (!metadata.isFile() || metadata.isSymbolicLink()) continue;
      totalFiles += 1;
      if (totalFiles > limits.maxTaskFiles) throw new Error("task registry exceeds its file limit");
      if (metadata.size > limits.maxTaskFileBytes) throw new Error("task record exceeds its byte limit");
      const content = await readBoundedRegularFile(absolute, limits.maxTaskFileBytes);
      scannedBytes += content.length;
      if (scannedBytes > limits.maxTaskScanBytes) throw new Error("task registry scan exceeds its byte limit");
      const contentKey = content.toString("base64");
      if (!uniqueContents.has(contentKey)) {
        uniqueContents.add(contentKey);
        uniqueBytes += content.length;
        if (uniqueBytes > limits.maxUniqueTaskBytes) {
          throw new Error("task registry unique content exceeds its byte limit");
        }
      }
      records.push({
        branch: worktree.branch,
        head: worktree.head,
        path: item.path,
        present_at_head: item.inHead,
        sha256: createHash("sha256").update(content).digest("hex"),
        tracked: item.tracked,
        worktree: worktree.path,
      });
    }
  }
  return records.sort((left, right) => compareText(left.worktree, right.worktree) || compareText(left.path, right.path));
}

async function collectSessions(
  environment: NodeJS.ProcessEnv,
  signal?: AbortSignal,
): Promise<TaskContextSessionEvidence[]> {
  const command = resolveIntercomCommand(environment);
  const result = await runBounded(
    command.executable,
    [...command.args, "list", "--json"],
    environment,
    signal,
  );
  if (result.code !== 0) {
    const detail = result.stderr.slice(0, 2_000).trim();
    throw new Error(`pi-intercom list failed${detail === "" ? "" : `: ${detail}`}`);
  }
  let payload: unknown;
  try {
    payload = JSON.parse(result.stdout);
  } catch {
    throw new Error("pi-intercom returned invalid JSON");
  }
  if (!isRecord(payload) || payload.ok !== true || !Array.isArray(payload.sessions)) {
    throw new Error("pi-intercom returned unsuccessful evidence");
  }
  const seen = new Set<string>();
  const sessions = await Promise.all(payload.sessions.map(async (value): Promise<TaskContextSessionEvidence> => {
    if (!isRecord(value)) throw new Error("pi-intercom returned an invalid session");
    const { cwd, id, name, status } = value;
    if (
      typeof cwd !== "string" || !isAbsolute(cwd) ||
      typeof id !== "string" || id === "" || seen.has(id) ||
      typeof name !== "string" || typeof status !== "string"
    ) {
      throw new Error("pi-intercom returned an invalid session");
    }
    seen.add(id);
    const resolvedCwd = resolve(cwd);
    return { cwd: await canonicalExistingPath(resolvedCwd), id, name, status };
  }));
  return sessions.sort((left, right) => compareText(left.name, right.name) || compareText(left.id, right.id));
}

function resolveIntercomCommand(environment: NodeJS.ProcessEnv): { executable: string; args: string[] } {
  const explicit = environment.PROJECTKOIOS_INTERCOM_EXECUTABLE;
  const candidate = explicit ?? resolve(homedir(), ".pi", "agent", "npm", "node_modules", "pi-intercom", "cli.mjs");
  if (!isAbsolute(candidate)) throw new Error("PROJECTKOIOS_INTERCOM_EXECUTABLE must be absolute");
  return candidate.endsWith(".mjs")
    ? { executable: process.execPath, args: [candidate] }
    : { executable: candidate, args: [] };
}

async function runBounded(
  executable: string,
  args: readonly string[],
  environment: NodeJS.ProcessEnv,
  signal?: AbortSignal,
): Promise<{ code: number | null; stdout: string; stderr: string }> {
  signal?.throwIfAborted();
  return await new Promise((resolvePromise, reject) => {
    const child = spawn(executable, [...args], {
      env: { ...environment, LC_ALL: "C", LANG: "C" },
      stdio: ["ignore", "pipe", "pipe"],
    });
    const stdout: Buffer[] = [];
    const stderr: Buffer[] = [];
    let stdoutBytes = 0;
    let stderrBytes = 0;
    let exceeded = false;
    const append = (chunk: Buffer, target: Buffer[], used: number): number => {
      const remaining = MAX_INTERCOM_BYTES - used;
      if (remaining <= 0) {
        exceeded = true;
        child.kill("SIGKILL");
        return used;
      }
      target.push(chunk.subarray(0, remaining));
      if (chunk.length > remaining) {
        exceeded = true;
        child.kill("SIGKILL");
        return MAX_INTERCOM_BYTES;
      }
      return used + chunk.length;
    };
    child.stdout.on("data", (chunk: Buffer) => { stdoutBytes = append(chunk, stdout, stdoutBytes); });
    child.stderr.on("data", (chunk: Buffer) => { stderrBytes = append(chunk, stderr, stderrBytes); });
    const abort = () => child.kill("SIGKILL");
    signal?.addEventListener("abort", abort, { once: true });
    const timeout = setTimeout(() => {
      child.kill("SIGKILL");
      reject(new Error("pi-intercom list timed out"));
    }, INTERCOM_TIMEOUT_MS);
    timeout.unref();
    child.once("error", (error) => {
      clearTimeout(timeout);
      signal?.removeEventListener("abort", abort);
      reject(new Error(`pi-intercom could not execute: ${error.message}`));
    });
    child.once("close", (code) => {
      clearTimeout(timeout);
      signal?.removeEventListener("abort", abort);
      if (signal?.aborted === true) {
        reject(signal.reason instanceof Error ? signal.reason : new Error("task-context evidence collection cancelled"));
        return;
      }
      if (exceeded) {
        reject(new Error("pi-intercom roster exceeds its byte limit"));
        return;
      }
      resolvePromise({
        code,
        stdout: Buffer.concat(stdout, stdoutBytes).toString("utf8"),
        stderr: Buffer.concat(stderr, stderrBytes).toString("utf8"),
      });
    });
  });
}

async function readBoundedRegularFile(path: string, maxBytes: number): Promise<Buffer> {
  const handle = await open(path, constants.O_RDONLY | constants.O_NOFOLLOW);
  try {
    const metadata = await handle.stat();
    if (!metadata.isFile() || metadata.size > maxBytes) {
      throw new Error("task record exceeds its byte limit");
    }
    const chunks: Buffer[] = [];
    let total = 0;
    while (total <= maxBytes) {
      const chunk = Buffer.allocUnsafe(Math.min(64 * 1024, maxBytes + 1 - total));
      const { bytesRead } = await handle.read(chunk, 0, chunk.length, null);
      if (bytesRead === 0) return Buffer.concat(chunks, total);
      chunks.push(chunk.subarray(0, bytesRead));
      total += bytesRead;
    }
    throw new Error("task record exceeds its byte limit");
  } finally {
    await handle.close();
  }
}

async function canonicalExistingPath(path: string): Promise<string> {
  try {
    return await realpath(path);
  } catch (error) {
    if (isErrno(error, "ENOENT")) return path;
    throw error;
  }
}

async function isDirectory(path: string): Promise<boolean> {
  try {
    return (await stat(path)).isDirectory();
  } catch (error) {
    if (isErrno(error, "ENOENT")) return false;
    throw error;
  }
}

function isErrno(error: unknown, code: string): boolean {
  return error instanceof Error && "code" in error && (error as NodeJS.ErrnoException).code === code;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function compareText(left: string, right: string): number {
  return Buffer.compare(Buffer.from(left), Buffer.from(right));
}

function normalizedLimits(overrides: Partial<TaskContextEvidenceLimits> | undefined): TaskContextEvidenceLimits {
  const limits = { ...DEFAULT_LIMITS, ...overrides };
  for (const [name, value] of Object.entries(limits)) {
    if (!Number.isSafeInteger(value) || value < 1) throw new RangeError(`${name} must be a positive integer`);
  }
  return limits;
}

async function loadPiGit(): Promise<PiGitModule> {
  piGitModule ??= import("@projectkoios/" + "pi-git") as Promise<PiGitModule>;
  return await piGitModule;
}
