import type { Readable, Writable } from "node:stream";
import { visit } from "jsonc-parser";

export const BRIDGE_PROTOCOL_VERSION = 1;
export const DEFAULT_MAX_FRAME_BYTES = 64 * 1024 * 1024;
const MAX_HEADER_BYTES = 8 * 1024;
const DEFAULT_REQUEST_TIMEOUT_MS = 30_000;

export type BridgeId = number | string;

export interface BridgeRequest {
  jsonrpc: "2.0";
  id: BridgeId;
  method: string;
  params: unknown;
}

export interface BridgeNotification {
  jsonrpc: "2.0";
  method: string;
  params: unknown;
}

export interface BridgeErrorValue {
  code: number;
  message: string;
  data?: unknown;
}

export interface BridgeResponse {
  jsonrpc: "2.0";
  id: BridgeId;
  result?: unknown;
  error?: BridgeErrorValue;
}

export class BridgeProtocolError extends Error {
  constructor(message: string, readonly code = -32_000) {
    super(message);
    this.name = "BridgeProtocolError";
  }
}

export type BridgeHandler = (
  params: unknown,
  signal: AbortSignal,
) => unknown | Promise<unknown>;

interface PendingRequest {
  resolve(value: unknown): void;
  reject(error: Error): void;
  timer: NodeJS.Timeout;
  removeAbortListener(): void;
}

export interface BridgeRequestOptions {
  signal?: AbortSignal;
  timeoutMs?: number;
}

export interface FramedJsonRpcPeerOptions {
  maxCallbackDepth?: number;
  maxFrameBytes?: number;
  maxInFlight?: number;
  requestTimeoutMs?: number;
}

export class FramedJsonRpcPeer {
  readonly #handlers = new Map<string, BridgeHandler>();
  readonly #pending = new Map<BridgeId, PendingRequest>();
  readonly #cancelled = new Set<BridgeId>();
  readonly #active = new Map<BridgeId, AbortController>();
  readonly #maxCallbackDepth: number;
  readonly #maxFrameBytes: number;
  readonly #maxInFlight: number;
  readonly #requestTimeoutMs: number;
  #buffer = Buffer.alloc(0);
  #expectedBodyBytes: number | null = null;
  #nextId = 1;
  #closed = false;

  constructor(
    private readonly input: Readable,
    private readonly output: Writable,
    options: FramedJsonRpcPeerOptions = {},
  ) {
    this.#maxCallbackDepth = options.maxCallbackDepth ?? 8;
    this.#maxFrameBytes = options.maxFrameBytes ?? DEFAULT_MAX_FRAME_BYTES;
    this.#maxInFlight = options.maxInFlight ?? 16;
    this.#requestTimeoutMs = options.requestTimeoutMs ?? DEFAULT_REQUEST_TIMEOUT_MS;
    if (!Number.isSafeInteger(this.#maxCallbackDepth) || this.#maxCallbackDepth < 1) {
      throw new RangeError("maxCallbackDepth must be positive");
    }
    if (!Number.isSafeInteger(this.#maxFrameBytes) || this.#maxFrameBytes < 1) {
      throw new RangeError("maxFrameBytes must be positive");
    }
    if (!Number.isSafeInteger(this.#maxInFlight) || this.#maxInFlight < 1) {
      throw new RangeError("maxInFlight must be positive");
    }
    input.on("data", (chunk: Buffer | string) => this.#accept(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk)));
    input.once("end", () => this.close(new BridgeProtocolError("bridge input ended")));
    input.once("error", (error) => this.close(error));
    output.once("error", (error) => this.close(error));
  }

  register(method: string, handler: BridgeHandler): void {
    if (method === "" || this.#handlers.has(method)) throw new Error(`bridge method is invalid or duplicate: ${method}`);
    this.#handlers.set(method, handler);
  }

  async request(
    method: string,
    params: unknown,
    options: number | BridgeRequestOptions = {},
  ): Promise<unknown> {
    if (this.#closed) throw new BridgeProtocolError("bridge is closed");
    if (this.#pending.size >= this.#maxInFlight) throw new BridgeProtocolError("bridge in-flight limit exceeded");
    const normalized = typeof options === "number" ? { timeoutMs: options } : options;
    const timeoutMs = normalized.timeoutMs ?? this.#requestTimeoutMs;
    if (!Number.isSafeInteger(timeoutMs) || timeoutMs < 1) throw new RangeError("timeoutMs must be positive");
    if (normalized.signal?.aborted === true) throw new BridgeProtocolError(`bridge request cancelled: ${method}`, -32_002);
    const id = this.#nextId++;
    const promise = new Promise<unknown>((resolve, reject) => {
      const cancel = (error: BridgeProtocolError) => {
        const pending = this.#pending.get(id);
        if (pending === undefined) return;
        this.#pending.delete(id);
        clearTimeout(pending.timer);
        pending.removeAbortListener();
        this.#rememberCancelled(id);
        this.#send({ jsonrpc: "2.0", method: "bridge.cancel", params: { id } });
        reject(error);
      };
      const timer = setTimeout(() => {
        cancel(new BridgeProtocolError(`bridge request timed out: ${method}`, -32_001));
      }, timeoutMs);
      timer.unref();
      const abort = () => cancel(new BridgeProtocolError(`bridge request cancelled: ${method}`, -32_002));
      normalized.signal?.addEventListener("abort", abort, { once: true });
      this.#pending.set(id, {
        resolve,
        reject,
        timer,
        removeAbortListener: () => normalized.signal?.removeEventListener("abort", abort),
      });
    });
    this.#send({ jsonrpc: "2.0", id, method, params });
    return await promise;
  }

  notify(method: string, params: unknown): void {
    if (this.#closed) throw new BridgeProtocolError("bridge is closed");
    this.#send({ jsonrpc: "2.0", method, params });
  }

  close(error: Error = new BridgeProtocolError("bridge closed")): void {
    if (this.#closed) return;
    this.#closed = true;
    for (const pending of this.#pending.values()) {
      clearTimeout(pending.timer);
      pending.removeAbortListener();
      pending.reject(error);
    }
    this.#pending.clear();
    for (const controller of this.#active.values()) controller.abort(error);
    this.#active.clear();
  }

  #send(message: BridgeRequest | BridgeNotification | BridgeResponse): void {
    const body = Buffer.from(JSON.stringify(message), "utf8");
    if (body.length > this.#maxFrameBytes) throw new BridgeProtocolError("bridge frame exceeds its byte limit");
    this.output.write(Buffer.concat([Buffer.from(`Content-Length: ${String(body.length)}\r\n\r\n`, "ascii"), body]));
  }

  #accept(chunk: Buffer): void {
    if (this.#closed) return;
    this.#buffer = Buffer.concat([this.#buffer, chunk]);
    try {
      while (true) {
        if (this.#expectedBodyBytes === null) {
          const boundary = this.#buffer.indexOf("\r\n\r\n");
          if (boundary < 0) {
            if (this.#buffer.length > MAX_HEADER_BYTES) throw new BridgeProtocolError("bridge header exceeds its byte limit");
            return;
          }
          const header = this.#buffer.subarray(0, boundary).toString("ascii");
          this.#buffer = this.#buffer.subarray(boundary + 4);
          const match = /^Content-Length: ([0-9]+)$/i.exec(header);
          if (match === null) throw new BridgeProtocolError("bridge header is malformed");
          const length = Number(match[1]);
          if (!Number.isSafeInteger(length) || length < 1 || length > this.#maxFrameBytes) {
            throw new BridgeProtocolError("bridge frame length is invalid");
          }
          this.#expectedBodyBytes = length;
        }
        if (this.#buffer.length < this.#expectedBodyBytes) return;
        const body = this.#buffer.subarray(0, this.#expectedBodyBytes);
        this.#buffer = this.#buffer.subarray(this.#expectedBodyBytes);
        this.#expectedBodyBytes = null;
        void this.#dispatch(parseStrictJson(body.toString("utf8")));
      }
    } catch (error) {
      this.close(error instanceof Error ? error : new BridgeProtocolError(String(error)));
      this.input.destroy(error instanceof Error ? error : undefined);
    }
  }

  async #dispatch(value: unknown): Promise<void> {
    if (!isObject(value) || value.jsonrpc !== "2.0") {
      this.close(new BridgeProtocolError("bridge message is malformed"));
      return;
    }
    if ("method" in value) {
      const method = value.method;
      if (
        typeof method !== "string" ||
        !("params" in value) ||
        "result" in value ||
        "error" in value
      ) {
        this.close(new BridgeProtocolError("bridge request is malformed"));
        return;
      }
      if (method === "bridge.cancel" && !("id" in value)) {
        if (!isObject(value.params) || !isBridgeId(value.params.id)) {
          this.close(new BridgeProtocolError("bridge cancellation is malformed"));
          return;
        }
        this.#active.get(value.params.id)?.abort(new BridgeProtocolError("bridge request cancelled", -32_002));
        return;
      }
      const handler = this.#handlers.get(method);
      if (!("id" in value)) {
        if (handler !== undefined) await handler(value.params, new AbortController().signal);
        return;
      }
      const id = value.id;
      if (!isBridgeId(id)) {
        this.close(new BridgeProtocolError("bridge request id is malformed"));
        return;
      }
      if (handler === undefined) {
        this.#send({ jsonrpc: "2.0", id, error: { code: -32_601, message: `unknown bridge method: ${method}` } });
        return;
      }
      if (this.#active.size >= this.#maxInFlight) {
        this.#send({ jsonrpc: "2.0", id, error: { code: -32_003, message: "bridge inbound in-flight limit exceeded" } });
        return;
      }
      if (this.#active.size >= this.#maxCallbackDepth) {
        this.#send({ jsonrpc: "2.0", id, error: { code: -32_004, message: "bridge callback depth limit exceeded" } });
        return;
      }
      const controller = new AbortController();
      this.#active.set(id, controller);
      try {
        const result = await handler(value.params, controller.signal);
        this.#send({ jsonrpc: "2.0", id, result: result === undefined ? null : result });
      } catch (error) {
        this.#send({
          jsonrpc: "2.0",
          id,
          error: {
            code: controller.signal.aborted ? -32_002 : -32_000,
            message: error instanceof Error ? error.message : String(error),
          },
        });
      } finally {
        this.#active.delete(id);
      }
      return;
    }
    if (
      !("id" in value) ||
      !isBridgeId(value.id) ||
      (("result" in value) === ("error" in value))
    ) {
      this.close(new BridgeProtocolError("bridge response is malformed"));
      return;
    }
    if (
      "error" in value &&
      (!isObject(value.error) ||
        !Number.isSafeInteger(value.error.code) ||
        typeof value.error.message !== "string")
    ) {
      this.close(new BridgeProtocolError("bridge error response is malformed"));
      return;
    }
    const pending = this.#pending.get(value.id);
    if (pending === undefined) {
      if (this.#cancelled.delete(value.id)) return;
      this.close(new BridgeProtocolError("bridge response id is unknown"));
      return;
    }
    this.#pending.delete(value.id);
    clearTimeout(pending.timer);
    pending.removeAbortListener();
    if ("error" in value && value.error !== undefined) {
      const message = isObject(value.error) && typeof value.error.message === "string" ? value.error.message : "bridge request failed";
      pending.reject(new BridgeProtocolError(message));
    } else {
      pending.resolve("result" in value ? value.result : null);
    }
  }

  #rememberCancelled(id: BridgeId): void {
    this.#cancelled.add(id);
    while (this.#cancelled.size > this.#maxInFlight * 4) {
      const oldest = this.#cancelled.values().next().value as BridgeId | undefined;
      if (oldest === undefined) break;
      this.#cancelled.delete(oldest);
    }
  }
}

function parseStrictJson(text: string): unknown {
  const objectProperties: Array<Set<string>> = [];
  let parseError = false;
  let duplicateProperty: string | undefined;
  visit(text, {
    onObjectBegin: () => { objectProperties.push(new Set()); },
    onObjectProperty: (property) => {
      const current = objectProperties.at(-1);
      if (current?.has(property) === true) duplicateProperty ??= property;
      current?.add(property);
    },
    onObjectEnd: () => { objectProperties.pop(); },
    onError: () => { parseError = true; },
  }, { allowTrailingComma: false, disallowComments: true });
  if (parseError) throw new BridgeProtocolError("bridge frame is not valid JSON");
  if (duplicateProperty !== undefined) {
    throw new BridgeProtocolError(`bridge frame has duplicate object key: ${duplicateProperty}`);
  }
  try {
    return JSON.parse(text) as unknown;
  } catch (error) {
    throw new BridgeProtocolError(`bridge frame is not valid JSON: ${String(error)}`);
  }
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isBridgeId(value: unknown): value is BridgeId {
  return typeof value === "string" || (typeof value === "number" && Number.isSafeInteger(value));
}
