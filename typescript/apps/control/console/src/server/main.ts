import { realpath, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import fastifyStatic from "@fastify/static";
import Fastify, { type FastifyReply, type FastifyRequest } from "fastify";
import { CollaborationRepository } from "@projectkoios/core/control/console/collaboration/repository";
import type { OpenUIStreamEvent } from "@projectkoios/core/control/console/contracts/events";
import type { PiBrowserSessionStreamEvent } from "@projectkoios/core/control/console/contracts/pi-session";
import {
  PiBrowserSessionBusyError,
  PiBrowserSessionController,
  type PiBrowserSessionService,
  PiBrowserSessionNotFoundError,
  PiSdkBrowserSessionProvider,
} from "@projectkoios/core/control/console/pi/browser-session";
import {
  PiOpenUIGenerator,
  type OpenUIGenerator,
} from "@projectkoios/core/control/console/pi/openui-generator";
import {
  TaskRepository,
  TaskRepositoryError,
} from "@projectkoios/core/control/console/tasks/repository";
import {
  loadControlConsoleConfig,
  parseValidatedWorkspace,
  type ControlConsoleConfig,
  type ValidatedWorkspace,
} from "./config.js";

type SseEvent = OpenUIStreamEvent | PiBrowserSessionStreamEvent;

function sendSse(raw: NodeJS.WritableStream, event: SseEvent): void {
  raw.write(`event: ${event.event}\n`);
  raw.write(`data: ${JSON.stringify(event.data)}\n\n`);
}

function exactObjectFields(value: unknown, allowed: readonly string[]): boolean {
  if (!value || typeof value !== "object" || Array.isArray(value)) return false;
  return Object.keys(value).every(key => allowed.includes(key));
}

function sessionError(error: unknown, reply: FastifyReply): unknown {
  if (error instanceof PiBrowserSessionNotFoundError) {
    return reply.code(404).send({ error: error.message });
  }
  if (error instanceof PiBrowserSessionBusyError) {
    return reply.code(409).send({ error: error.message });
  }
  reply.log.error({ err: error }, "Pi session operation failed");
  return reply.code(500).send({ error: "Pi session operation failed" });
}

export async function buildServer(
  config: ControlConsoleConfig,
  generator?: OpenUIGenerator,
  browserSessions?: PiBrowserSessionService,
) {
  const server = Fastify({ logger: true });
  const allowedOrigins = new Set([
    `http://${config.server.host}:${config.server.port}`,
    `http://${config.server.host}:${config.web.developmentPort}`,
  ]);
  server.addHook("preHandler", async (request, reply) => {
    if (request.method !== "POST" || !request.url.startsWith("/api/")) return;
    const origin = request.headers.origin;
    if (origin && !allowedOrigins.has(origin)) {
      return reply.code(403).send({ error: "Cross-origin API mutation is not allowed" });
    }
  });
  const tasks = new TaskRepository(
    config.workspace.repositoryWorktree,
    config.documents,
  );
  await tasks.loadProject();
  const collaboration = new CollaborationRepository(
    config.workspace.repositoryWorktree,
    config.workspace.identity,
  );
  const repositoryRoot = await realpath(config.workspace.repositoryWorktree.root);
  const openui = generator ?? new PiOpenUIGenerator(
    repositoryRoot,
    config.openui,
    config.workspace.piAgentDirectory,
  );
  const piSessions = browserSessions ?? new PiBrowserSessionController(
    new PiSdkBrowserSessionProvider(
      repositoryRoot,
      config.workspace.piSessionDirectory,
      undefined,
      config.workspace.piAgentDirectory,
    ),
    config.piSession,
  );
  server.addHook("onClose", async () => {
    piSessions.dispose();
  });

  server.get("/api/project", async (_request, reply) => {
    try {
      return await tasks.loadProject();
    } catch (error) {
      if (error instanceof TaskRepositoryError) {
        return reply.code(404).send({ error: error.message });
      }
      throw error;
    }
  });

  const taskResponse = async (id: string, reply: FastifyReply) => {
    try {
      return await tasks.loadTask(id);
    } catch (error) {
      if (error instanceof TaskRepositoryError) {
        return reply.code(404).send({ error: error.message });
      }
      throw error;
    }
  };

  server.get<{ Querystring: { task?: string } }>("/api/task", async (request, reply) =>
    taskResponse(request.query.task ?? "", reply),
  );
  server.get("/api/collaboration", async () => collaboration.load());

  const streamTask = async (
    id: string,
    request: FastifyRequest,
    reply: FastifyReply,
  ): Promise<unknown> => {
    let snapshot;
    try {
      snapshot = await tasks.loadTask(id);
    } catch (error) {
      if (error instanceof TaskRepositoryError) {
        return reply.code(404).send({ error: error.message });
      }
      throw error;
    }

    reply.hijack();
    const raw = reply.raw;
    raw.statusCode = 200;
    raw.setHeader("Content-Type", "text/event-stream; charset=utf-8");
    raw.setHeader("Cache-Control", "no-store");
    raw.setHeader("Connection", "keep-alive");
    raw.setHeader("X-Content-Type-Options", "nosniff");
    raw.flushHeaders();

    const abortController = new AbortController();
    request.raw.once("close", () => abortController.abort());
    try {
      await openui.generate(
        snapshot,
        event => {
          if (!raw.destroyed) sendSse(raw, event);
        },
        abortController.signal,
      );
    } catch (error) {
      request.log.error({ err: error }, "OpenUI generation failed");
      if (!raw.destroyed) {
        sendSse(raw, {
          event: "error",
          data: { message: "OpenUI generation failed" },
        });
      }
    } finally {
      if (!raw.destroyed) raw.end();
    }
    return undefined;
  };

  server.get<{ Querystring: { task?: string } }>("/api/task/openui", async (request, reply) =>
    streamTask(request.query.task ?? "", request, reply),
  );

  server.get("/api/pi/session", async (request, reply) => {
    try {
      return await piSessions.snapshot(request.signal);
    } catch (error) {
      return sessionError(error, reply);
    }
  });

  server.post<{ Body: { action?: string; sessionId?: string } }>(
    "/api/pi/session",
    async (request, reply) => {
      try {
        const allowed = request.body.action === "resume"
          ? ["action", "sessionId"]
          : ["action"];
        if (!exactObjectFields(request.body, allowed)) {
          return reply.code(400).send({
            error: "Pi session request contains unsupported fields",
          });
        }
        if (request.body.action === "create") return await piSessions.create();
        if (request.body.action === "resume") {
          return await piSessions.resume(request.body.sessionId ?? "");
        }
        return reply.code(400).send({ error: "Pi session action must be create or resume" });
      } catch (error) {
        return sessionError(error, reply);
      }
    },
  );

  server.post("/api/pi/session/abort", async (_request, reply) => {
    try {
      return await piSessions.abort();
    } catch (error) {
      return sessionError(error, reply);
    }
  });

  server.post<{ Body: { text?: string } }>(
    "/api/pi/session/prompt",
    async (request, reply) => {
      if (!exactObjectFields(request.body, ["text"])) {
        return reply.code(400).send({
          error: "Pi session prompt contains unsupported fields",
        });
      }
      if (typeof request.body.text !== "string" || !request.body.text.trim()) {
        return reply.code(400).send({ error: "Pi session prompt text is required" });
      }
      if (request.body.text.length > config.piSession.maxPromptCharacters) {
        return reply.code(413).send({ error: "Pi session prompt exceeds the configured limit" });
      }

      reply.hijack();
      const raw = reply.raw;
      raw.statusCode = 200;
      raw.setHeader("Content-Type", "text/event-stream; charset=utf-8");
      raw.setHeader("Cache-Control", "no-store");
      raw.setHeader("Connection", "keep-alive");
      raw.setHeader("X-Content-Type-Options", "nosniff");
      raw.flushHeaders();
      try {
        await piSessions.prompt(request.body.text, event => {
          if (!raw.destroyed) sendSse(raw, event);
        });
      } catch (error) {
        request.log.error({ err: error }, "Pi session prompt failed");
        if (!raw.destroyed) {
          sendSse(raw, {
            event: "error",
            data: { message: "Pi session prompt failed" },
          });
        }
      } finally {
        if (!raw.destroyed) raw.end();
      }
      return undefined;
    },
  );

  const webRoot = path.resolve(
    path.dirname(config.configPath),
    config.web.buildDirectory,
  );
  if ((await stat(webRoot).catch(() => undefined))?.isDirectory()) {
    await server.register(fastifyStatic, {
      root: webRoot,
      wildcard: false,
      setHeaders(response) {
        response.header("Access-Control-Allow-Origin", "*");
        response.header("X-Content-Type-Options", "nosniff");
      },
    });
  }

  return server;
}

function argument(arguments_: string[], name: string): string | undefined {
  const index = arguments_.indexOf(name);
  if (index < 0) return undefined;
  const value = arguments_[index + 1];
  if (value === undefined) throw new Error(`${name} requires a value`);
  return value;
}

export function entrypointWorkspace(
  arguments_: string[],
): ValidatedWorkspace | undefined {
  const source = argument(arguments_, "--validated-workspace");
  if (source !== undefined) return parseValidatedWorkspace(source);
  if (
    arguments_.includes("--allow-unvalidated-development") &&
    argument(arguments_, "--runtime-token") === undefined
  ) {
    return undefined;
  }
  throw new Error("production startup requires a validated repository workspace");
}

async function main(): Promise<void> {
  const arguments_ = process.argv.slice(2);
  const validatedWorkspace = entrypointWorkspace(arguments_);
  const config = await loadControlConsoleConfig(
    process.cwd(),
    argument(arguments_, "--config"),
    validatedWorkspace,
  );
  const server = await buildServer(config);
  await server.listen(config.server);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await main();
}
