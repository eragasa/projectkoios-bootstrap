import { stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import fastifyStatic from "@fastify/static";
import Fastify, { type FastifyReply, type FastifyRequest } from "fastify";
import { CollaborationRepository } from "@projectkoios/core/control/console/collaboration/repository";
import type { OpenUIStreamEvent } from "@projectkoios/core/control/console/contracts/events";
import {
  PiOpenUIGenerator,
  type OpenUIGenerator,
} from "@projectkoios/core/control/console/pi/openui-generator";
import {
  TaskRepository,
  TaskRepositoryError,
} from "@projectkoios/core/control/console/tasks/repository";
import { loadControlConsoleConfig, type ControlConsoleConfig } from "./config.js";

function sendSse(raw: NodeJS.WritableStream, event: OpenUIStreamEvent): void {
  raw.write(`event: ${event.event}\n`);
  raw.write(`data: ${JSON.stringify(event.data)}\n\n`);
}

export async function buildServer(
  config: ControlConsoleConfig,
  generator: OpenUIGenerator = new PiOpenUIGenerator(
    config.repositoryWorktree.root,
    config.openui,
  ),
) {
  const server = Fastify({ logger: true });
  const tasks = new TaskRepository(config.repositoryWorktree, config.documents);
  const collaboration = new CollaborationRepository(config.repositoryWorktree);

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
      await generator.generate(
        snapshot,
        event => {
          if (!raw.destroyed) sendSse(raw, event);
        },
        abortController.signal,
      );
    } catch (error) {
      const message = error instanceof Error ? error.message : "OpenUI generation failed";
      if (!raw.destroyed) sendSse(raw, { event: "error", data: { message } });
    } finally {
      if (!raw.destroyed) raw.end();
    }
    return undefined;
  };

  server.get<{ Querystring: { task?: string } }>("/api/task/openui", async (request, reply) =>
    streamTask(request.query.task ?? "", request, reply),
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

function configArgument(arguments_: string[]): string | undefined {
  const index = arguments_.indexOf("--config");
  return index >= 0 ? arguments_[index + 1] : undefined;
}

async function main(): Promise<void> {
  const config = await loadControlConsoleConfig(
    process.cwd(),
    configArgument(process.argv.slice(2)),
  );
  const server = await buildServer(config);
  await server.listen(config.server);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await main();
}
