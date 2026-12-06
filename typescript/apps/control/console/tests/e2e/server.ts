import type { OpenUIStreamEvent } from "@projectkoios/core/control/console/contracts/events";
import {
  PI_BROWSER_SESSION_SCHEMA,
  type PiBrowserActiveSession,
  type PiBrowserSessionSnapshot,
  type PiBrowserSessionStreamEvent,
  type PiBrowserSessionSummary,
  type PiTranscriptEntry,
} from "@projectkoios/core/control/console/contracts/pi-session";
import type { PiBrowserSessionService } from "@projectkoios/core/control/console/pi/browser-session";
import type { OpenUIGenerator } from "@projectkoios/core/control/console/pi/openui-generator";
import { loadControlConsoleConfig } from "../../src/server/config.js";
import { buildServer } from "../../src/server/main.js";

const timestamp = "2026-01-01T00:00:00.000Z";
const persisted: PiBrowserSessionSummary = {
  id: "e2e-persisted-session",
  name: "Project Koios control console",
  created: timestamp,
  modified: timestamp,
  messageCount: 1,
  firstMessage: "Persisted E2E session",
};

function activeSession(id = "e2e-active-session"): PiBrowserActiveSession {
  return {
    id,
    name: "E2E browser session",
    provider: "e2e",
    model: "deterministic",
    thinkingLevel: "off",
    busy: false,
    transcript: [],
  };
}

class BrowserAuditSessions implements PiBrowserSessionService {
  private active: PiBrowserActiveSession | null = null;
  private pendingPrompt: { aborted: boolean; resolve: () => void } | undefined;

  public async snapshot(): Promise<PiBrowserSessionSnapshot> {
    return {
      schema: PI_BROWSER_SESSION_SCHEMA,
      limits: { maxPromptCharacters: 20_000, maxTranscriptEntries: 500 },
      active: this.active,
      available: [persisted],
    };
  }

  public async create(): Promise<PiBrowserSessionSnapshot> {
    this.active = activeSession();
    return this.snapshot();
  }

  public async resume(sessionId: string): Promise<PiBrowserSessionSnapshot> {
    this.active = activeSession(sessionId);
    return this.snapshot();
  }

  public async prompt(
    text: string,
    sink: (event: PiBrowserSessionStreamEvent) => void,
  ): Promise<void> {
    if (!this.active) throw new Error("No active E2E session");
    const user: PiTranscriptEntry = {
      id: "e2e-user-entry",
      role: "user",
      timestamp,
      content: [{ type: "text", text }],
    };
    const assistant: PiTranscriptEntry = {
      id: "e2e-assistant-entry",
      role: "assistant",
      timestamp,
      content: [{
        type: "text",
        text: [
          "Browser audit response.",
          "```openui",
          'root = TaskDashboard("Browser audit", "Contained response", [metric], [panel])',
          'metric = Metric("Result", "Passed")',
          'panel = TaskPanel("Evidence", "Deterministic E2E", ["No provider call"])',
          "```",
        ].join("\n"),
      }],
    };
    this.active = {
      ...this.active,
      busy: true,
      transcript: [...this.active.transcript, user],
    };
    sink({ event: "session", data: this.active });
    sink({ event: "transcript", data: { entry: user } });
    if (text === "Wait for abort") {
      const pending: { aborted: boolean; resolve: () => void } = {
        aborted: false,
        resolve: () => void 0,
      };
      await new Promise<void>(resolve => {
        pending.resolve = resolve;
        this.pendingPrompt = pending;
      });
      if (this.pendingPrompt === pending) this.pendingPrompt = undefined;
      sink({ event: "settled", data: { aborted: pending.aborted } });
      return;
    }
    sink({ event: "text", data: { delta: "Browser audit response." } });
    this.active = {
      ...this.active,
      busy: false,
      transcript: [...this.active.transcript, assistant],
    };
    sink({ event: "transcript", data: { entry: assistant } });
    sink({ event: "settled", data: { aborted: false } });
  }

  public async abort(): Promise<PiBrowserSessionSnapshot> {
    if (this.active) this.active = { ...this.active, busy: false };
    if (this.pendingPrompt) {
      this.pendingPrompt.aborted = true;
      this.pendingPrompt.resolve();
    }
    return this.snapshot();
  }

  public dispose(): void {
    if (this.pendingPrompt) {
      this.pendingPrompt.aborted = true;
      this.pendingPrompt.resolve();
      this.pendingPrompt = undefined;
    }
    this.active = null;
  }
}

const browserAuditOpenUI: OpenUIGenerator = {
  async generate(_snapshot, sink, signal): Promise<void> {
    const events: OpenUIStreamEvent[] = [
      { event: "ready", data: { provider: "e2e", model: "deterministic" } },
      {
        event: "message",
        data: {
          text: [
            'root = TaskDashboard("Browser audit", "Read-only preview", [metric], [panel])',
            'metric = Metric("Result", "Passed")',
            'panel = TaskPanel("Evidence", "Deterministic E2E", ["No provider call"])',
          ].join("\n"),
        },
      },
      { event: "settled", data: { aborted: signal?.aborted === true } },
    ];
    for (const event of events) sink(event);
  },
};

const config = await loadControlConsoleConfig(
  process.cwd(),
  "apps/control/console/control-console.config.json",
);
const server = await buildServer(
  config,
  browserAuditOpenUI,
  new BrowserAuditSessions(),
);

const shutdown = async (): Promise<void> => {
  await server.close();
  process.exit(0);
};
process.once("SIGINT", () => void shutdown());
process.once("SIGTERM", () => void shutdown());

await server.listen(config.server);
