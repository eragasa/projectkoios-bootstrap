import { afterEach, describe, expect, it, vi } from "vitest";
import {
  PI_BROWSER_SESSION_SCHEMA,
  type PiBrowserSessionSnapshot,
} from "@projectkoios/core/control/console/contracts/pi-session";
import type { PiBrowserSessionService } from "@projectkoios/core/control/console/pi/browser-session";
import type { OpenUIGenerator } from "@projectkoios/core/control/console/pi/openui-generator";
import { loadControlConsoleConfig } from "../../src/server/config.js";
import {
  buildServer,
  requireDevelopmentEntrypoint,
} from "../../src/server/main.js";

const servers: Array<Awaited<ReturnType<typeof buildServer>>> = [];
const taskId = "projectkoios.tasks.pi-harness-collaboration-console#evolve-control-console";

afterEach(async () => {
  await Promise.all(servers.splice(0).map(server => server.close()));
});

function browserSessionService(
  overrides: Partial<PiBrowserSessionService> = {},
): PiBrowserSessionService {
  const snapshot: PiBrowserSessionSnapshot = {
    schema: PI_BROWSER_SESSION_SCHEMA,
    limits: { maxPromptCharacters: 20_000, maxTranscriptEntries: 500 },
    active: null,
    available: [],
  };
  return {
    snapshot: vi.fn(async () => snapshot),
    create: vi.fn(async () => snapshot),
    resume: vi.fn(async () => snapshot),
    prompt: vi.fn(async (_text, sink) => {
      sink({
        event: "session",
        data: {
          id: "fixture-session",
          name: "Project Koios control console",
          provider: "fixture",
          model: "fixture-model",
          thinkingLevel: "off",
          busy: false,
          transcript: [],
        },
      });
      sink({ event: "text", data: { delta: "hello" } });
      sink({ event: "settled", data: { aborted: false } });
    }),
    abort: vi.fn(async () => snapshot),
    dispose: vi.fn(),
    ...overrides,
  };
}

async function start(
  generator: OpenUIGenerator,
  browserSessions: PiBrowserSessionService = browserSessionService(),
): Promise<string> {
  const config = await loadControlConsoleConfig(process.cwd());
  const server = await buildServer(config, generator, browserSessions);
  servers.push(server);
  return server.listen({ host: config.server.host, port: 0 });
}

describe("control-console server", () => {
  it("keeps Fastify startup development-only", () => {
    expect(() => requireDevelopmentEntrypoint([])).toThrow(
      "Fastify startup is available only in development mode",
    );
    expect(() =>
      requireDevelopmentEntrypoint(["--allow-unvalidated-development"]),
    ).not.toThrow();
    expect(() =>
      requireDevelopmentEntrypoint([
        "--allow-unvalidated-development",
        "--runtime-token",
        "managed",
      ]),
    ).toThrow("Fastify startup is available only in development mode");
    expect(() =>
      requireDevelopmentEntrypoint([
        "--allow-unvalidated-development",
        "--validated-workspace",
        "{}",
      ]),
    ).toThrow("Fastify startup is available only in development mode");
  });

  it("serves configured authoritative task JSON", async () => {
    const origin = await start({ async generate() {} });
    const response = await fetch(`${origin}/api/project`);
    const project = await response.json() as { schema: string; tasks: Array<{ id: string }> };
    expect(project.schema).toBe("projectkoios.control.task-project:2");
    expect(project.tasks.map(task => task.id)).toContain(taskId);
  });

  it("preserves generated event order in the SSE response", async () => {
    const origin = await start({
      async generate(_snapshot, sink) {
        sink({ event: "ready", data: { model: "test", provider: "fixture" } });
        sink({ event: "text", data: { delta: "root = " } });
        sink({ event: "message", data: { text: "root = TaskDashboard()" } });
        sink({ event: "settled", data: { aborted: false } });
      },
    });

    const response = await fetch(`${origin}/api/task/openui?task=${encodeURIComponent(taskId)}`);
    const body = await response.text();
    expect(response.headers.get("content-type")).toContain("text/event-stream");
    expect(body.indexOf("event: ready")).toBeLessThan(body.indexOf("event: text"));
    expect(body.indexOf("event: text")).toBeLessThan(body.indexOf("event: message"));
    expect(body.indexOf("event: message")).toBeLessThan(body.indexOf("event: settled"));
  });

  it("turns generation failures into bounded SSE error events", async () => {
    const origin = await start({
      async generate() {
        throw new Error("fixture failure");
      },
    });

    const response = await fetch(`${origin}/api/task/openui?task=${encodeURIComponent(taskId)}`);
    await expect(response.text()).resolves.toContain(
      'event: error\ndata: {"message":"OpenUI generation failed"}',
    );
  });

  it("creates and resumes only through the typed Pi session service", async () => {
    const sessions = browserSessionService();
    const origin = await start({ async generate() {} }, sessions);

    const createResponse = await fetch(`${origin}/api/pi/session`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "create" }),
    });
    const resumeResponse = await fetch(`${origin}/api/pi/session`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "resume", sessionId: "fixture-session" }),
    });

    expect(createResponse.status).toBe(200);
    expect(resumeResponse.status).toBe(200);
    expect(sessions.create).toHaveBeenCalledOnce();
    expect(sessions.resume).toHaveBeenCalledWith("fixture-session");
  });

  it("streams ordered Pi session events for one submitted prompt", async () => {
    const sessions = browserSessionService();
    const origin = await start({ async generate() {} }, sessions);

    const response = await fetch(`${origin}/api/pi/session/prompt`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
      body: JSON.stringify({ text: "Hello" }),
    });
    const body = await response.text();

    expect(body.indexOf("event: session")).toBeLessThan(body.indexOf("event: text"));
    expect(body.indexOf("event: text")).toBeLessThan(body.indexOf("event: settled"));
    expect(sessions.prompt).toHaveBeenCalledWith("Hello", expect.any(Function));
  });

  it("keeps unexpected Pi failures path-free", async () => {
    const sessions = browserSessionService({
      snapshot: vi.fn(async () => {
        throw new Error("/Users/example/.pi/agent/sessions/private.jsonl");
      }),
      prompt: vi.fn(async () => {
        throw new Error("/Users/example/repository/private.txt");
      }),
    });
    const origin = await start({ async generate() {} }, sessions);

    const snapshotResponse = await fetch(`${origin}/api/pi/session`);
    const promptResponse = await fetch(`${origin}/api/pi/session/prompt`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: "Hello" }),
    });
    const snapshotBody = await snapshotResponse.text();
    const promptBody = await promptResponse.text();

    expect(snapshotResponse.status).toBe(500);
    expect(snapshotBody).toContain("Pi session operation failed");
    expect(promptBody).toContain(
      'event: error\ndata: {"message":"Pi session prompt failed"}',
    );
    expect(`${snapshotBody}${promptBody}`).not.toContain("/Users/");
  });

  it("rejects an oversized prompt before opening an event stream", async () => {
    const sessions = browserSessionService();
    const origin = await start({ async generate() {} }, sessions);

    const response = await fetch(`${origin}/api/pi/session/prompt`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: "x".repeat(20_001) }),
    });

    expect(response.status).toBe(413);
    expect(sessions.prompt).not.toHaveBeenCalled();
  });

  it("rejects browser attempts to submit server workspace paths", async () => {
    const sessions = browserSessionService();
    const origin = await start({ async generate() {} }, sessions);

    const createResponse = await fetch(`${origin}/api/pi/session`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "create", repositoryRoot: "/tmp/escape" }),
    });
    const promptResponse = await fetch(`${origin}/api/pi/session/prompt`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: "Hello", sessionDirectory: "/tmp/sessions" }),
    });

    expect(createResponse.status).toBe(400);
    expect(promptResponse.status).toBe(400);
    expect(sessions.create).not.toHaveBeenCalled();
    expect(sessions.prompt).not.toHaveBeenCalled();
  });

  it("rejects cross-origin browser mutation requests", async () => {
    const sessions = browserSessionService();
    const origin = await start({ async generate() {} }, sessions);

    const response = await fetch(`${origin}/api/pi/session`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Origin: "https://example.invalid",
      },
      body: JSON.stringify({ action: "create" }),
    });

    expect(response.status).toBe(403);
    expect(sessions.create).not.toHaveBeenCalled();
  });

  it("uses an explicit abort endpoint and disposes the session service on close", async () => {
    const sessions = browserSessionService();
    const origin = await start({ async generate() {} }, sessions);

    const response = await fetch(`${origin}/api/pi/session/abort`, { method: "POST" });
    expect(response.status).toBe(200);
    expect(sessions.abort).toHaveBeenCalledOnce();

    const server = servers.pop()!;
    await server.close();
    expect(sessions.dispose).toHaveBeenCalledOnce();
  });
});
