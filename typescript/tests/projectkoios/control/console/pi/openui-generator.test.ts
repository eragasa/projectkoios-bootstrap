import { describe, expect, it, vi } from "vitest";
import {
  appendBoundedResponse,
  withDisposedSession,
} from "../../../../../src/projectkoios/control/console/pi/openui-generator.js";

describe("Pi OpenUI lifecycle helpers", () => {
  it("rejects response text beyond the configured limit", () => {
    expect(() => appendBoundedResponse("1234", "56", 5)).toThrow(
      "OpenUI response exceeded the configured limit",
    );
    expect(appendBoundedResponse("1234", "5", 5)).toBe("12345");
  });

  it("disposes the Pi session when generation fails", async () => {
    const session = { dispose: vi.fn() };

    await expect(
      withDisposedSession(session, async () => {
        throw new Error("generation failed");
      }),
    ).rejects.toThrow("generation failed");
    expect(session.dispose).toHaveBeenCalledOnce();
  });
});
