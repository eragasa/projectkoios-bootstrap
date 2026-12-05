import { afterEach, describe, expect, it } from "vitest";
import type { OpenUIGenerator } from "@projectkoios/core/control/console/pi/openui-generator";
import { loadControlConsoleConfig } from "../../src/server/config.js";
import { buildServer } from "../../src/server/main.js";

const servers: Array<Awaited<ReturnType<typeof buildServer>>> = [];
const taskId = "projectkoios.tasks.pi-harness-collaboration-console#evolve-control-console";

afterEach(async () => {
  await Promise.all(servers.splice(0).map(server => server.close()));
});

async function start(generator: OpenUIGenerator): Promise<string> {
  const config = await loadControlConsoleConfig(process.cwd());
  const server = await buildServer(config, generator);
  servers.push(server);
  return server.listen({ host: config.server.host, port: 0 });
}

describe("control-console server", () => {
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
    await expect(response.text()).resolves.toContain('event: error\ndata: {"message":"fixture failure"}');
  });
});
