import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import {
  type AgentSessionEvent,
  SessionManager,
} from "@earendil-works/pi-coding-agent";
import { describe, expect, it, vi } from "vitest";
import type { PiBrowserSessionStreamEvent } from "../../../../../src/projectkoios/control/console/contracts/pi-session.js";
import {
  PiBrowserSessionBusyError,
  PiBrowserSessionController,
  type PiBrowserSessionProvider,
  PiBrowserSessionNotFoundError,
  PiSdkBrowserSessionProvider,
  projectPiSessionEntry,
  projectPiTranscript,
} from "../../../../../src/projectkoios/control/console/pi/browser-session.js";

const config = {
  maxPromptCharacters: 100,
  maxEventCharacters: 100,
  maxTranscriptEntries: 10,
  maxSessions: 10,
};

type ProvidedSession = Awaited<ReturnType<PiBrowserSessionProvider["create"]>>;

function fakeSession(
  id: string,
  promptEvents: AgentSessionEvent[] = [],
  manager: SessionManager = SessionManager.inMemory("/repository"),
): ProvidedSession & { dispose: ReturnType<typeof vi.fn> } {
  manager.appendSessionInfo("Project Koios control console");
  let listener: ((event: AgentSessionEvent) => void) | undefined;
  const dispose = vi.fn();
  return {
    sessionId: id,
    sessionName: "Project Koios control console",
    sessionManager: manager,
    model: { id: "fixture-model", provider: "fixture" },
    thinkingLevel: "off",
    isStreaming: false,
    abort: vi.fn(async () => {}),
    dispose,
    subscribe(next: Parameters<ProvidedSession["subscribe"]>[0]) {
      listener = next;
      return () => {
        listener = undefined;
      };
    },
    async prompt() {
      for (const event of promptEvents) listener?.(event);
    },
  } as unknown as ProvidedSession & { dispose: ReturnType<typeof vi.fn> };
}

function provider(sessions: ProvidedSession[]): PiBrowserSessionProvider {
  let index = 0;
  return {
    async create() {
      const session = sessions[index++];
      if (!session) throw new Error("missing fixture session");
      return session;
    },
    async resume() {
      const session = sessions[index++];
      if (!session) throw new Error("missing fixture session");
      return session;
    },
    async list() {
      return [];
    },
  };
}

describe("Pi browser session transcript projection", () => {
  it("projects visible active-branch entries without system messages", () => {
    const manager = SessionManager.inMemory("/repository");
    manager.appendMessage({ role: "system", content: "hidden", timestamp: 1 });
    manager.appendMessage({ role: "user", content: "hello", timestamp: 2 });
    manager.appendCustomMessageEntry("hidden", "not displayed", false);
    manager.appendCustomMessageEntry("visible", "shown", true);

    expect(projectPiTranscript(manager, config)).toEqual([
      expect.objectContaining({ role: "user", content: [{ type: "text", text: "hello" }] }),
      expect.objectContaining({ role: "custom", content: [{ type: "text", text: "shown" }] }),
    ]);
  });

  it("bounds text without exposing reasoning", () => {
    const entry = projectPiSessionEntry({
      type: "message",
      id: "assistant-entry",
      parentId: null,
      timestamp: "2026-01-01T00:00:00.000Z",
      message: {
        role: "assistant",
        content: [
          { type: "thinking", thinking: "private reasoning" },
          { type: "text", text: "abcdefghijklmnopqrstuvwxyz" },
        ],
        api: "fixture",
        provider: "fixture",
        model: "fixture",
        usage: {
          input: 0,
          output: 0,
          cacheRead: 0,
          cacheWrite: 0,
          totalTokens: 0,
          cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 },
        },
        stopReason: "stop",
        timestamp: 1,
      },
    }, 20);

    expect(entry).toEqual(expect.objectContaining({
      role: "assistant",
      content: [{ type: "text", text: "abcdefgh…[truncated]" }],
    }));
    expect(JSON.stringify(entry)).not.toContain("private reasoning");
  });

  it("bounds projected tool arguments", () => {
    const entry = projectPiSessionEntry({
      type: "message",
      id: "assistant-entry",
      parentId: null,
      timestamp: "2026-01-01T00:00:00.000Z",
      message: {
        role: "assistant",
        content: [{
          type: "toolCall",
          id: "call-1",
          name: "read",
          arguments: { path: "abcdefghijklmnopqrstuvwxyz" },
        }],
        api: "fixture",
        provider: "fixture",
        model: "fixture",
        usage: {
          input: 0,
          output: 0,
          cacheRead: 0,
          cacheWrite: 0,
          totalTokens: 0,
          cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 },
        },
        stopReason: "stop",
        timestamp: 1,
      },
    }, 20);

    expect(entry).toEqual(expect.objectContaining({
      content: [expect.objectContaining({
        type: "tool-call",
        name: "read",
        argumentsJson: expect.stringMatching(/…\[truncated\]$/),
      })],
    }));
  });

  it("exposes image media types without sending base64 image data", () => {
    const entry = projectPiSessionEntry({
      type: "message",
      id: "user-entry",
      parentId: null,
      timestamp: "2026-01-01T00:00:00.000Z",
      message: {
        role: "user",
        content: [{ type: "image", data: "secret-base64", mimeType: "image/png" }],
        timestamp: 1,
      },
    }, 100);

    expect(entry).toEqual(expect.objectContaining({
      content: [{ type: "image", mimeType: "image/png" }],
    }));
    expect(JSON.stringify(entry)).not.toContain("secret-base64");
  });
});

describe("PiBrowserSessionController", () => {
  it("lists bounded browser-owned sessions independently", async () => {
    const fixtureProvider = provider([]);
    fixtureProvider.list = vi.fn(async () => [{
      id: "session-id",
      name: "Project Koios control console",
      created: "2026-01-01T00:00:00.000Z",
      modified: "2026-01-01T00:00:00.000Z",
      messageCount: 1,
      firstMessage: "hello",
    }]);
    const controller = new PiBrowserSessionController(
      fixtureProvider,
      config,
    );

    await expect(controller.list()).resolves.toEqual([
      expect.objectContaining({ id: "session-id", firstMessage: "hello" }),
    ]);
  });

  it("owns one active session and disposes the replaced session", async () => {
    const first = fakeSession("first");
    const second = fakeSession("second");
    const controller = new PiBrowserSessionController(provider([first, second]), config);

    await expect(controller.create()).resolves.toEqual(expect.objectContaining({
      active: expect.objectContaining({ id: "first" }),
    }));
    await expect(controller.resume("second")).resolves.toEqual(expect.objectContaining({
      active: expect.objectContaining({ id: "second" }),
    }));
    expect(first.dispose).toHaveBeenCalledOnce();
  });

  it("preserves projected SDK event order for one prompt", async () => {
    const manager = SessionManager.inMemory("/repository");
    const entryId = manager.appendMessage({ role: "user", content: "hello", timestamp: 1 });
    const entry = manager.getEntry(entryId)!;
    const session = fakeSession("active", [
      {
        type: "message_update",
        message: { role: "user", content: "hello", timestamp: 1 },
        assistantMessageEvent: { type: "text_delta", delta: "answer" },
      } as AgentSessionEvent,
      {
        type: "tool_execution_start",
        toolCallId: "call-1",
        toolName: "read",
        args: { path: "README.md" },
      },
      { type: "entry_appended", entry },
      { type: "agent_settled", aborted: false },
    ]);
    const controller = new PiBrowserSessionController(provider([session]), config);
    await controller.create();
    const events: PiBrowserSessionStreamEvent[] = [];

    await controller.prompt("hello", event => events.push(event));

    expect(events.map(event => event.event)).toEqual([
      "session",
      "text",
      "tool-start",
      "transcript",
      "settled",
    ]);
  });

  it("aborts and rejects a response that exceeds the configured stream limit", async () => {
    const session = fakeSession("active", [
      {
        type: "message_update",
        message: { role: "user", content: "hello", timestamp: 1 },
        assistantMessageEvent: { type: "text_delta", delta: "a".repeat(60) },
      } as AgentSessionEvent,
      {
        type: "message_update",
        message: { role: "user", content: "hello", timestamp: 1 },
        assistantMessageEvent: { type: "text_delta", delta: "b".repeat(60) },
      } as AgentSessionEvent,
    ]);
    const controller = new PiBrowserSessionController(provider([session]), config);
    await controller.create();

    await expect(controller.prompt("hello", () => {})).rejects.toThrow(
      "Assistant response exceeds the configured limit",
    );
    expect(session.abort).toHaveBeenCalledOnce();
  });

  it("releases prompt state after failure so the session can recover", async () => {
    const session = fakeSession("active");
    let attempts = 0;
    session.prompt = vi.fn(async () => {
      attempts += 1;
      if (attempts === 1) throw new Error("provider failed");
    });
    const controller = new PiBrowserSessionController(provider([session]), config);
    await controller.create();

    await expect(controller.prompt("first", () => {})).rejects.toThrow("provider failed");
    await expect(controller.prompt("second", () => {})).resolves.toBeUndefined();
  });

  it("rejects replacement while the active session is streaming", async () => {
    const active = fakeSession("active");
    Object.defineProperty(active, "isStreaming", { value: true });
    const replacement = fakeSession("replacement");
    const controller = new PiBrowserSessionController(provider([active, replacement]), config);
    await controller.create();

    await expect(controller.create()).rejects.toBeInstanceOf(PiBrowserSessionBusyError);
    expect(replacement.dispose).not.toHaveBeenCalled();
  });
});

describe("PiSdkBrowserSessionProvider", () => {
  it("lists only Pi-native sessions marked as browser-owned", async () => {
    const root = await mkdtemp(path.join(tmpdir(), "koios-pi-browser-"));
    const sessionDirectory = path.join(root, "sessions");
    const owned = SessionManager.create(root, sessionDirectory);
    owned.appendSessionInfo("Project Koios control console");
    owned.appendMessage({ role: "user", content: "owned", timestamp: 1 });
    const unrelated = SessionManager.create(root, sessionDirectory);
    unrelated.appendSessionInfo("Unrelated TUI session");
    unrelated.appendMessage({ role: "user", content: "unrelated", timestamp: 2 });

    const sessions = await new PiSdkBrowserSessionProvider(root, sessionDirectory).list();

    expect(sessions.map(session => session.id)).toEqual([owned.getSessionId()]);
  });

  it("resumes an exact browser-owned Pi session id without accepting a path", async () => {
    const root = await mkdtemp(path.join(tmpdir(), "koios-pi-browser-"));
    const sessionDirectory = path.join(root, "sessions");
    const manager = SessionManager.create(root, sessionDirectory);
    manager.appendSessionInfo("Project Koios control console");
    manager.appendMessage({ role: "user", content: "owned", timestamp: 1 });
    const factory = vi.fn(async (opened: SessionManager) =>
      fakeSession(opened.getSessionId(), [], opened));
    const provider = new PiSdkBrowserSessionProvider(root, sessionDirectory, factory);

    const session = await provider.resume(manager.getSessionId());

    expect(session.sessionId).toBe(manager.getSessionId());
    expect(factory).toHaveBeenCalledOnce();
  });

  it("rejects resuming an unmarked Pi session before creating an agent", async () => {
    const root = await mkdtemp(path.join(tmpdir(), "koios-pi-browser-"));
    const sessionDirectory = path.join(root, "sessions");
    const manager = SessionManager.create(root, sessionDirectory);
    manager.appendSessionInfo("Unrelated TUI session");
    manager.appendMessage({ role: "user", content: "unrelated", timestamp: 1 });

    await expect(
      new PiSdkBrowserSessionProvider(root, sessionDirectory).resume(manager.getSessionId()),
    ).rejects.toBeInstanceOf(PiBrowserSessionNotFoundError);
  });
});
