import { describe, expect, it, vi } from "vitest";
import { createPythonProxyTools } from "../../../../../src/projectkoios/control/console/pi/tool-proxy.js";

const configuration = {
  maxPathCharacters: 1024,
  maxQueryCharacters: 256,
  maxSearchResults: 100,
  maxReadLines: 1000,
  maxGitDiffPaths: 16,
};

describe("createPythonProxyTools", () => {
  it("executes the reviewed proxy through the Python callback", async () => {
    const invoke = vi.fn(async () => ({
      content: [{ type: "text", text: "workspace" }],
      details: { schema: "fixture" },
      isError: false,
    }));
    const [tool] = createPythonProxyTools(
      ["projectkoios_workspace"],
      configuration,
      invoke,
    );
    if (!tool) throw new Error("missing tool");

    const result = await tool.execute(
      "call-1",
      {},
      undefined,
      undefined,
      {} as never,
    );

    expect(invoke).toHaveBeenCalledWith(
      {
        toolCallId: "call-1",
        name: "projectkoios_workspace",
        arguments: {},
      },
      undefined,
    );
    expect(result.content).toEqual([{ type: "text", text: "workspace" }]);
  });

  it("exposes only the seven reviewed sequential repository proxies", () => {
    const tools = createPythonProxyTools(
      [
        "projectkoios_workspace",
        "projectkoios_read_file",
        "projectkoios_search",
        "projectkoios_edit_file",
        "projectkoios_write_file",
        "projectkoios_git_status",
        "projectkoios_git_diff",
      ],
      configuration,
      async () => ({ content: [{ type: "text", text: "ok" }] }),
    );

    expect(tools.map(tool => tool.name)).toEqual([
      "projectkoios_workspace",
      "projectkoios_read_file",
      "projectkoios_search",
      "projectkoios_edit_file",
      "projectkoios_write_file",
      "projectkoios_git_status",
      "projectkoios_git_diff",
    ]);
    expect(tools.every(tool => tool.executionMode === "sequential")).toBe(true);
  });

  it("builds strict proxy bounds from repository configuration", () => {
    const [read, search, diff] = createPythonProxyTools(
      [
        "projectkoios_read_file",
        "projectkoios_search",
        "projectkoios_git_diff",
      ],
      {
        ...configuration,
        maxPathCharacters: 17,
        maxQueryCharacters: 19,
        maxSearchResults: 7,
        maxReadLines: 23,
        maxGitDiffPaths: 3,
      },
      async () => ({ content: [{ type: "text", text: "ok" }] }),
    );

    expect(read?.parameters).toMatchObject({
      properties: {
        path: { maxLength: 17 },
        maxLines: { maximum: 23 },
      },
    });
    expect(search?.parameters).toMatchObject({
      properties: {
        query: { maxLength: 19 },
        maxResults: { maximum: 7 },
      },
    });
    expect(diff?.parameters).toMatchObject({
      properties: { paths: { maxItems: 3 } },
    });
  });

  it("rejects unsupported tools and malformed Python results", async () => {
    expect(() =>
      createPythonProxyTools(["read"], configuration, async () => ({})),
    ).toThrow("unsupported Pi proxy tool");
    const [tool] = createPythonProxyTools(
      ["projectkoios_workspace"],
      configuration,
      async () => ({ content: [{ type: "image", data: "secret" }] }),
    );
    if (!tool) throw new Error("missing tool");

    await expect(
      tool.execute("call-1", {}, undefined, undefined, {} as never),
    ).rejects.toThrow("invalid content");
  });

  it("forwards cancellation to the full-duplex callback", async () => {
    const observed = vi.fn();
    const [tool] = createPythonProxyTools(
      ["projectkoios_workspace"],
      configuration,
      async (_invocation, signal) => {
        observed(signal?.aborted);
        throw new Error("cancelled");
      },
    );
    if (!tool) throw new Error("missing tool");
    const controller = new AbortController();
    controller.abort();

    await expect(
      tool.execute("call-1", {}, controller.signal, undefined, {} as never),
    ).rejects.toThrow("cancelled");
    expect(observed).toHaveBeenCalledWith(true);
  });
});
