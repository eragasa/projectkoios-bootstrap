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

const relativePath = Type.String({
  minLength: 1,
  maxLength: 1024,
  description: "Repository-relative POSIX path; absolute and parent paths are forbidden.",
});
const sha256 = Type.String({
  pattern: "^[0-9a-f]{64}$",
  description: "Exact SHA-256 digest returned by projectkoios_read_file.",
});

const DEFINITIONS = {
  projectkoios_workspace: {
    name: "projectkoios_workspace",
    label: "Project Koios workspace",
    description: (
      "Return the opaque identity of the immutable server-configured Project " +
      "Koios workspace. This tool exposes no repository path."
    ),
    promptSnippet: "Inspect the configured opaque workspace identity",
    parameters: Type.Object({}, { additionalProperties: false }),
  },
  projectkoios_read_file: {
    name: "projectkoios_read_file",
    label: "Read repository file",
    description: (
      "Read bounded UTF-8 text from one contained regular repository file. " +
      "Symlinks, credentials, .git, absolute paths, and traversal are rejected."
    ),
    promptSnippet: "Read a bounded contained repository text file",
    parameters: Type.Object(
      {
        path: relativePath,
        startLine: Type.Optional(Type.Integer({ minimum: 1 })),
        maxLines: Type.Optional(Type.Integer({ minimum: 1, maximum: 1000 })),
      },
      { additionalProperties: false },
    ),
  },
  projectkoios_search: {
    name: "projectkoios_search",
    label: "Search repository text",
    description: (
      "Search bounded contained UTF-8 repository files for a literal string. " +
      "Generated dependency trees, symlinks, credentials, and .git are skipped."
    ),
    promptSnippet: "Search repository text with bounded literal matching",
    parameters: Type.Object(
      {
        query: Type.String({ minLength: 1, maxLength: 256 }),
        path: Type.Optional(relativePath),
        caseSensitive: Type.Optional(Type.Boolean()),
        maxResults: Type.Optional(Type.Integer({ minimum: 1, maximum: 100 })),
      },
      { additionalProperties: false },
    ),
  },
  projectkoios_edit_file: {
    name: "projectkoios_edit_file",
    label: "Exact edit repository file",
    description: (
      "Replace one unique exact UTF-8 text occurrence in a contained regular " +
      "file. Requires the current SHA-256 digest and writes atomically. Generic " +
      "edits cannot mutate protected task or architecture authority records."
    ),
    promptSnippet: "Apply a digest-guarded unique exact repository edit",
    parameters: Type.Object(
      {
        path: relativePath,
        expectedSha256: sha256,
        oldText: Type.String({ minLength: 1 }),
        newText: Type.String(),
      },
      { additionalProperties: false },
    ),
  },
  projectkoios_write_file: {
    name: "projectkoios_write_file",
    label: "Write repository file",
    description: (
      "Atomically create or replace one contained UTF-8 repository file. Omit " +
      "expectedSha256 only to create a new file; replacement requires the exact " +
      "current digest. Parent directories are never created. Protected authority " +
      "records, credentials, symlinks, and .git are rejected."
    ),
    promptSnippet: "Create or digest-guard replace one repository text file",
    parameters: Type.Object(
      {
        path: relativePath,
        content: Type.String(),
        expectedSha256: Type.Optional(sha256),
      },
      { additionalProperties: false },
    ),
  },
  projectkoios_git_status: {
    name: "projectkoios_git_status",
    label: "Inspect Git status",
    description: (
      "Return bounded NUL-safe Git porcelain status from the configured repository. " +
      "This read-only tool cannot stage, commit, push, merge, or publish."
    ),
    promptSnippet: "Inspect bounded repository Git status",
    parameters: Type.Object({}, { additionalProperties: false }),
  },
  projectkoios_git_diff: {
    name: "projectkoios_git_diff",
    label: "Inspect Git diff",
    description: (
      "Return a bounded no-color Git diff for one to sixteen explicit contained " +
      "non-sensitive paths. External diff and textconv execution are disabled."
    ),
    promptSnippet: "Inspect bounded Git diff for explicit repository paths",
    parameters: Type.Object(
      {
        paths: Type.Array(relativePath, { minItems: 1, maxItems: 16 }),
      },
      { additionalProperties: false },
    ),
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
  if (value.isError !== undefined && typeof value.isError !== "boolean") {
    throw new Error("Python Pi tool callback returned an invalid error flag");
  }
  return {
    content,
    details: value.details,
    isError: value.isError === true,
  };
}

function isProxyToolName(name: string): name is ProxyToolName {
  return Object.prototype.hasOwnProperty.call(DEFINITIONS, name);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
