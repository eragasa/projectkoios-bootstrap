import { mkdir, writeFile } from "node:fs/promises";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import type { OpenUIGenerator } from "@projectkoios/core/control/console/pi/openui-generator";
import { loadControlConsoleConfig } from "../../src/server/config.js";
import { buildServer } from "../../src/server/main.js";

const servers: Array<Awaited<ReturnType<typeof buildServer>>> = [];

afterEach(async () => {
  await Promise.all(servers.splice(0).map(server => server.close()));
});

async function repositoryFixture(): Promise<string> {
  const root = await mkdtemp(path.join(tmpdir(), "koios-console-server-"));
  await mkdir(path.join(root, "docs", "tasks", "example"), { recursive: true });
  await writeFile(path.join(root, "docs", "tasks", "index.md"), "# Tasks\n- [ ] [Example](example/)\n");
  await writeFile(path.join(root, "docs", "tasks", "example", "index.md"), "# Example\n");
  return root;
}

async function start(generator: OpenUIGenerator): Promise<string> {
  const fileConfig = await loadControlConsoleConfig(process.cwd());
  const server = await buildServer(
    { ...fileConfig, repositoryRoot: await repositoryFixture() },
    generator,
  );
  servers.push(server);
  const address = await server.listen({ host: fileConfig.server.host, port: 0 });
  return address;
}

describe("control-console server", () => {
  it("preserves generated event order in the SSE response", async () => {
    const origin = await start({
      async generate(_snapshot, sink) {
        sink({ event: "ready", data: { model: "test", provider: "fixture" } });
        sink({ event: "text", data: { delta: "root = " } });
        sink({ event: "message", data: { text: "root = TaskDashboard()" } });
        sink({ event: "settled", data: { aborted: false } });
      },
    });

    const response = await fetch(`${origin}/api/tasks/example/openui`);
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

    const response = await fetch(`${origin}/api/tasks/example/openui`);
    await expect(response.text()).resolves.toContain(
      'event: error\ndata: {"message":"fixture failure"}',
    );
  });
});
