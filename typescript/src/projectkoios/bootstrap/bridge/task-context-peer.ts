#!/usr/bin/env node

import { stdin, stdout } from "node:process";
import {
  BRIDGE_PROTOCOL_VERSION,
  FramedJsonRpcPeer,
} from "./protocol.js";
import { collectTaskContextEvidence } from "./task-context-evidence.js";

const peer = new FramedJsonRpcPeer(stdin, stdout);
let initialized = false;

peer.register("bridge.initialize", (params) => {
  if (
    !isRecord(params) ||
    params.protocolVersion !== BRIDGE_PROTOCOL_VERSION ||
    !Array.isArray(params.capabilities) ||
    !params.capabilities.includes("taskContext.compose")
  ) {
    throw new Error("unsupported bridge protocol or peer capabilities");
  }
  initialized = true;
  return {
    protocolVersion: BRIDGE_PROTOCOL_VERSION,
    capabilities: ["taskContext.resolve"],
    peer: "projectkoios-bootstrap-typescript",
  };
});

peer.register("taskContext.resolve", async (params, signal) => {
  if (!initialized) throw new Error("bridge must be initialized first");
  if (
    !isRecord(params) ||
    typeof params.repositoryRoot !== "string" ||
    !isRecord(params.request)
  ) {
    throw new Error("taskContext.resolve requires repositoryRoot and request");
  }
  const evidence = await collectTaskContextEvidence(params.repositoryRoot, { signal });
  return await peer.request(
    "taskContext.compose",
    { evidence, request: params.request },
    { signal },
  );
});

peer.register("bridge.shutdown", () => {
  setImmediate(() => process.exit(0));
  return { accepted: true };
});

stdin.resume();

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
