import type { ToolDefinition } from "@earendil-works/pi-coding-agent";
import { Type } from "typebox";

export interface PythonToolInvocation {
  toolCallId: string;
  name: string;
  arguments: Record<string, unknown>;
}

export type PythonToolInvoker = (
  invocation: PythonToolInvocation,
  signal: AbortSignal | undefined,
) => Promise<unknown>;

const workspaceParameters = Type.Object({}, { additionalProperties: false });

const DEFINITIONS = {
  projectkoios_workspace: {
    name: "projectkoios_workspace",
    label: "Project Koios workspace",
    description: (
      "Return the opaque identity of the server-configured Project Koios " +
      "workspace. This tool exposes no repository path or filesystem access."
    ),
    promptSnippet: "Inspect the configured opaque workspace identity",
    parameters: workspaceParameters,
  },
} as const;

type ProxyToolName = keyof typeof DEFINITIONS;

export function createPythonProxyTools(
  enabledNames: readonly string[],
  invoke: PythonToolInvoker,
): ToolDefinition[] {
  return enabledNames.map(name => {
    if (!isProxyToolName(name)) {
      throw new Error(`Python requested an unsupported Pi proxy tool: ${name}`);
    }
    const definition = DEFINITIONS[name];
    return {
      ...definition,
      executionMode: "sequential",
      async execute(toolCallId, argumentsValue, signal) {
        const result = await invoke(
          {
            toolCallId,
            name,
            arguments: argumentsValue as Record<string, unknown>,
          },
          signal,
        );
        return parseToolResult(result);
      },
    } satisfies ToolDefinition;
  });
}

function parseToolResult(value: unknown): {
  content: Array<{ type: "text"; text: string }>;
  details: unknown;
  isError: boolean;
} {
  if (!isRecord(value) || !Array.isArray(value.content)) {
    throw new Error("Python Pi tool callback returned an invalid result");
  }
  const content = value.content.map(block => {
    if (
      !isRecord(block) ||
      block.type !== "text" ||
      typeof block.text !== "string"
    ) {
      throw new Error("Python Pi tool callback returned invalid content");
    }
    return { type: "text" as const, text: block.text };
  });
  if (content.length === 0 || content.length > 32) {
    throw new Error("Python Pi tool callback returned invalid content");
  }
  if (
    value.isError !== undefined &&
    typeof value.isError !== "boolean"
  ) {
    throw new Error("Python Pi tool callback returned an invalid error flag");
  }
  const isError = value.isError === true;
  return {
    content,
    details: value.details,
    isError,
  };
}

function isProxyToolName(name: string): name is ProxyToolName {
  return Object.prototype.hasOwnProperty.call(DEFINITIONS, name);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
