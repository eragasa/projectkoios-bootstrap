import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { PassThrough } from "node:stream";
import { describe, expect, it } from "vitest";
import { FramedJsonRpcPeer } from "../../../../src/projectkoios/bootstrap/bridge/protocol.js";

describe("FramedJsonRpcPeer", () => {
  it("round-trips the shared cross-language fixture", async () => {
    const fixture = JSON.parse(await readFile(
      resolve(process.cwd(), "../specs/json/bridge/task-context-v1.json"),
      "utf8",
    )) as { evidence: unknown; protocol_version: number };
    const aToB = new PassThrough();
    const bToA = new PassThrough();
    const a = new FramedJsonRpcPeer(bToA, aToB);
    const b = new FramedJsonRpcPeer(aToB, bToA);
    b.register("fixture", () => fixture.evidence);

    await expect(a.request("fixture", { protocolVersion: fixture.protocol_version })).resolves.toEqual(fixture.evidence);

    a.close();
    b.close();
  });

  it("allows either peer to initiate requests", async () => {
    const aToB = new PassThrough();
    const bToA = new PassThrough();
    const a = new FramedJsonRpcPeer(bToA, aToB);
    const b = new FramedJsonRpcPeer(aToB, bToA);
    a.register("double", (params) => Number(params) * 2);
    b.register("upper", (params) => String(params).toUpperCase());

    await expect(a.request("upper", "bridge")).resolves.toBe("BRIDGE");
    await expect(b.request("double", 21)).resolves.toBe(42);

    a.close();
    b.close();
  });

  it("propagates cancellation without poisoning the connection", async () => {
    const aToB = new PassThrough();
    const bToA = new PassThrough();
    const a = new FramedJsonRpcPeer(bToA, aToB);
    const b = new FramedJsonRpcPeer(aToB, bToA);
    let observedCancellation: (() => void) | undefined;
    const cancelled = new Promise<void>((resolve) => { observedCancellation = resolve; });
    b.register("slow", async (_params, signal) => {
      await new Promise<never>((_resolve, reject) => {
        signal.addEventListener("abort", () => {
          observedCancellation?.();
          reject(signal.reason);
        }, { once: true });
      });
    });
    b.register("ready", () => true);
    const controller = new AbortController();
    const request = a.request("slow", {}, { signal: controller.signal });
    controller.abort();

    await expect(request).rejects.toThrow(/cancelled/);
    await cancelled;
    await expect(a.request("ready", {})).resolves.toBe(true);

    a.close();
    b.close();
  });

  it("rejects duplicate JSON object keys", async () => {
    const input = new PassThrough();
    const output = new PassThrough();
    const peer = new FramedJsonRpcPeer(input, output);
    const request = peer.request("waiting", {});
    const body = Buffer.from('{"jsonrpc":"2.0","id":1,"id":1,"result":true}');
    input.write(Buffer.concat([
      Buffer.from(`Content-Length: ${String(body.length)}\r\n\r\n`),
      body,
    ]));

    await expect(request).rejects.toThrow(/duplicate object key/);
  });

  it("rejects frames above the configured bound", () => {
    const input = new PassThrough();
    const output = new PassThrough();
    const peer = new FramedJsonRpcPeer(input, output, { maxFrameBytes: 8 });
    expect(() => peer.notify("too-large", { value: "0123456789" })).toThrow(/byte limit/);
    peer.close();
  });
});
