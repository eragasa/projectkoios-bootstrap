import { describe, expect, it } from "vitest";
import { parsePublicIntercomRoster } from "../../../../../src/projectkoios/control/console/collaboration/repository.js";

describe("parsePublicIntercomRoster", () => {
  it("accepts the bounded public CLI roster shape", () => {
    expect(parsePublicIntercomRoster(JSON.stringify({
      ok: true,
      sessions: [{
        id: "session-id",
        name: "projectkoios-bootstrap:example",
        model: "provider/model",
        status: "idle",
        cwd: "/repository",
      }],
    }))).toEqual([expect.objectContaining({ id: "session-id", status: "idle" })]);
  });

  it("rejects incomplete session records", () => {
    expect(() => parsePublicIntercomRoster(JSON.stringify({
      ok: true,
      sessions: [{ id: "session-id", cwd: "/repository" }],
    }))).toThrow("pi-intercom returned an invalid session record");
  });
});
