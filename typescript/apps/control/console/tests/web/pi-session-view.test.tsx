/** @vitest-environment jsdom */

import React from "react";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PI_BROWSER_SESSION_SCHEMA } from "@projectkoios/core/control/console/contracts/pi-session";

const client = vi.hoisted(() => ({
  abortPiSession: vi.fn(),
  createPiSession: vi.fn(),
  getPiSession: vi.fn(),
  resumePiSession: vi.fn(),
  streamPiPrompt: vi.fn(),
}));

vi.mock("../../src/web/client.js", () => client);

import { PiSessionView } from "../../src/web/PiSessionView.js";

const snapshot = {
  schema: PI_BROWSER_SESSION_SCHEMA,
  limits: { maxPromptCharacters: 20_000, maxTranscriptEntries: 500 },
  active: {
    id: "session-1",
    name: "Project Koios control console",
    provider: "fixture",
    model: "fixture-model",
    thinkingLevel: "off",
    busy: false,
    transcript: [{
      id: "assistant-1",
      role: "assistant" as const,
      timestamp: "2026-01-01T00:00:00.000Z",
      content: [{
        type: "text" as const,
        text: 'root = TaskDashboard("Session", "Existing response", [], [])',
      }],
    }],
  },
  available: [],
};

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("PiSessionView", () => {
  it("loads the active Pi-native session and renders OpenUI only from an existing response", async () => {
    client.getPiSession.mockResolvedValue(snapshot);

    render(<PiSessionView />);

    await waitFor(() => expect(screen.getByText(/fixture\/fixture-model/)).toBeTruthy());
    fireEvent.click(screen.getByRole("button", { name: "Render contained OpenUI" }));
    expect(screen.getByTitle("Assistant-produced OpenUI")).toBeTruthy();
    expect(client.streamPiPrompt).not.toHaveBeenCalled();
  });

  it("submits one prompt through the ordered SSE client", async () => {
    const completed = {
      ...snapshot,
      active: {
        ...snapshot.active,
        transcript: [
          ...snapshot.active.transcript,
          {
            id: "assistant-2",
            role: "assistant" as const,
            timestamp: "2026-01-01T00:01:00.000Z",
            content: [{ type: "text" as const, text: "Hello" }],
          },
        ],
      },
    };
    client.getPiSession.mockResolvedValueOnce(snapshot).mockResolvedValue(completed);
    client.streamPiPrompt.mockImplementation(async (_text, onEvent) => {
      onEvent({ event: "text", data: { delta: "Hello" } });
      onEvent({
        event: "transcript",
        data: { entry: completed.active.transcript.at(-1)! },
      });
      onEvent({ event: "settled", data: { aborted: false } });
    });

    render(<PiSessionView />);
    await waitFor(() => expect(screen.getByPlaceholderText("Prompt the active Pi session")).toBeTruthy());
    fireEvent.change(screen.getByPlaceholderText("Prompt the active Pi session"), {
      target: { value: "Continue" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Send" }));

    await waitFor(() => expect(client.streamPiPrompt).toHaveBeenCalledWith(
      "Continue",
      expect.any(Function),
      expect.any(AbortSignal),
    ));
    expect(await screen.findByText("Hello")).toBeTruthy();
  });
});
