#!/usr/bin/env node

import { stdin, stdout } from "node:process";
import { realpath } from "node:fs/promises";
import {
  BRIDGE_PROTOCOL_VERSION,
  FramedJsonRpcPeer,
} from "@projectkoios/core/bootstrap/bridge/protocol";
import { CollaborationRepository } from "@projectkoios/core/control/console/collaboration/repository";
import type { TaskSnapshot } from "@projectkoios/core/control/console/contracts/tasks";
import {
  PiBrowserSessionController,
  PiSdkBrowserSessionProvider,
} from "@projectkoios/core/control/console/pi/browser-session";
import { PiOpenUIGenerator } from "@projectkoios/core/control/console/pi/openui-generator";
import { TaskRepository } from "@projectkoios/core/control/console/tasks/repository";
import {
  loadControlConsoleConfig,
  parseValidatedWorkspaceValue,
  type ControlConsoleConfig,
} from "./config.js";

const MAX_ACTIVE_OPERATIONS = 8;

const CAPABILITIES = [
  "console.initialize",
  "project.get",
  "task.get",
  "collaboration.get",
  "openui.start",
  "pi.snapshot",
  "pi.create",
  "pi.resume",
  "pi.abort",
  "pi.prompt.start",
  "console.cancel",
] as const;

interface Services {
  config: ControlConsoleConfig;
  tasks: TaskRepository;
  collaboration: CollaborationRepository;
  openui: PiOpenUIGenerator;
  piSessions: PiBrowserSessionController;
}

interface ActiveOperation {
  cancel(): void | Promise<void>;
}

const peer = new FramedJsonRpcPeer(stdin, stdout);
const operations = new Map<string, ActiveOperation>();
let bridgeInitialized = false;
let services: Services | undefined;

peer.register("bridge.initialize", (params) => {
  if (
    !isRecord(params) ||
    params.protocolVersion !== BRIDGE_PROTOCOL_VERSION ||
    !Array.isArray(params.capabilities) ||
    !params.capabilities.includes("console.event")
  ) {
    throw new Error("unsupported bridge protocol or peer capabilities");
  }
  bridgeInitialized = true;
  return {
    protocolVersion: BRIDGE_PROTOCOL_VERSION,
    capabilities: [...CAPABILITIES],
    peer: "projectkoios-control-console-pi",
  };
});

peer.register("console.initialize", async (params) => {
  if (!bridgeInitialized) throw new Error("bridge must be initialized first");
  if (services !== undefined) throw new Error("console peer is already initialized");
  if (
    !hasExactFields(params, ["configPath", "workspace", "limits"]) ||
    typeof params.configPath !== "string" ||
    !isRecord(params.workspace) ||
    !isRecord(params.limits)
  ) {
    throw new Error("console.initialize parameters are invalid");
  }
  const config = await loadControlConsoleConfig(
    process.cwd(),
    params.configPath,
    parseValidatedWorkspaceValue(params.workspace),
  );
  requireExactLimits(config, params.limits);
  const repositoryRoot = await realpath(config.workspace.repositoryWorktree.root);
  services = {
    config,
    tasks: new TaskRepository(config.workspace.repositoryWorktree, config.documents),
    collaboration: new CollaborationRepository(
      config.workspace.repositoryWorktree,
      config.workspace.identity,
    ),
    openui: new PiOpenUIGenerator(
      repositoryRoot,
      config.openui,
      config.workspace.piAgentDirectory,
    ),
    piSessions: new PiBrowserSessionController(
      new PiSdkBrowserSessionProvider(
        repositoryRoot,
        config.workspace.piSessionDirectory,
        undefined,
        config.workspace.piAgentDirectory,
      ),
      config.piSession,
    ),
  };
  await services.tasks.loadProject();
  return { ready: true };
});

peer.register("project.get", async (params) => {
  requireExactFields(params, []);
  return await required().tasks.loadProject();
});
peer.register("task.get", async (params) => {
  requireExactFields(params, ["taskId"]);
  const taskId = requiredText(params, "taskId");
  return await required().tasks.loadTask(taskId);
});
peer.register("collaboration.get", async (params) => {
  requireExactFields(params, []);
  return await required().collaboration.load();
});
peer.register("pi.snapshot", async (params, signal) => {
  requireExactFields(params, []);
  return await required().piSessions.snapshot(signal);
});
peer.register("pi.create", async (params) => {
  requireExactFields(params, []);
  return await required().piSessions.create();
});
peer.register("pi.resume", async (params) => {
  requireExactFields(params, ["sessionId"]);
  return await required().piSessions.resume(requiredText(params, "sessionId"));
});
peer.register("pi.abort", async (params) => {
  requireExactFields(params, []);
  return await required().piSessions.abort();
});

peer.register("openui.start", (params) => {
  requireExactFields(params, ["operationId", "task"]);
  const operationId = operation(params);
  if (!isRecord(params.task)) {
    throw new Error("openui.start requires a task snapshot");
  }
  const controller = new AbortController();
  operations.set(operationId, { cancel: () => controller.abort() });
  void required().openui.generate(
    params.task as unknown as TaskSnapshot,
    event => notifyEvent(operationId, event),
    controller.signal,
  ).then(
    () => finish(operationId, "complete"),
    error => finish(operationId, "error", error),
  );
  return { accepted: true };
});

peer.register("pi.prompt.start", (params) => {
  requireExactFields(params, ["operationId", "text"]);
  const operationId = operation(params);
  const text = requiredText(params, "text");
  const sessions = required().piSessions;
  operations.set(operationId, { cancel: async () => { await sessions.abort(); } });
  void sessions.prompt(text, event => notifyEvent(operationId, event)).then(
    () => finish(operationId, "complete"),
    error => finish(operationId, "error", error),
  );
  return { accepted: true };
});

peer.register("console.cancel", async (params) => {
  requireExactFields(params, ["operationId"]);
  const operationId = requiredText(params, "operationId");
  await operations.get(operationId)?.cancel();
  return { accepted: true };
});

peer.register("bridge.shutdown", (params) => {
  requireExactFields(params, []);
  shutdown();
  setImmediate(() => process.exit(0));
  return { accepted: true };
});

stdin.once("end", () => {
  shutdown();
  setImmediate(() => process.exit(0));
});
stdin.resume();

function required(): Services {
  if (services === undefined) throw new Error("console peer is not initialized");
  return services;
}

function operation(params: unknown): string {
  if (operations.size >= MAX_ACTIVE_OPERATIONS) {
    throw new Error("Pi peer active-operation limit exceeded");
  }
  const operationId = requiredText(params, "operationId");
  if (!/^[0-9a-f]{32}$/u.test(operationId) || operations.has(operationId)) {
    throw new Error("operationId is invalid or already active");
  }
  return operationId;
}

function requiredText(params: unknown, name: string): string {
  if (!isRecord(params) || typeof params[name] !== "string" || params[name] === "") {
    throw new Error(`${name} is required`);
  }
  return params[name];
}

function notifyEvent(operationId: string, event: unknown): void {
  if (!operations.has(operationId)) return;
  peer.notify("console.event", { operationId, kind: "event", event });
}

function finish(operationId: string, kind: "complete" | "error", error?: unknown): void {
  if (!operations.delete(operationId)) return;
  peer.notify("console.event", {
    operationId,
    kind,
    ...(kind === "error"
      ? {
          message: (error instanceof Error ? error.message : "Pi peer stream failed")
            .slice(0, 2_000),
        }
      : {}),
  });
}

function shutdown(): void {
  for (const operation of operations.values()) void operation.cancel();
  operations.clear();
  services?.piSessions.dispose();
  services = undefined;
}

function requireExactLimits(config: ControlConsoleConfig, limits: Record<string, unknown>): void {
  const expected = {
    documents: {
      maxDocumentBytes: config.documents.maxDocumentBytes,
      maxDocuments: config.documents.maxDocuments,
    },
    openui: config.openui,
    piSession: config.piSession,
  };
  if (JSON.stringify(limits) !== JSON.stringify(expected)) {
    throw new Error("validated control-console limits do not match configuration");
  }
}

function hasExactFields(value: unknown, fields: readonly string[]): value is Record<string, unknown> {
  return isRecord(value)
    && Object.keys(value).length === fields.length
    && Object.keys(value).every(name => fields.includes(name));
}

function requireExactFields(value: unknown, fields: readonly string[]): asserts value is Record<string, unknown> {
  if (!hasExactFields(value, fields)) {
    throw new Error("peer method parameters contain unsupported fields");
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
