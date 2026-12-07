import {
  createAgentSession,
  DefaultResourceLoader,
  getAgentDir,
  type AgentSession,
  type AgentSessionEvent,
  SessionManager,
  SettingsManager,
  type ToolDefinition,
} from "@earendil-works/pi-coding-agent";
import type {
  PiBrowserActiveSession,
  PiBrowserSessionSnapshot,
  PiBrowserSessionStreamEvent,
  PiBrowserSessionSummary,
  PiTranscriptContent,
  PiTranscriptEntry,
} from "../contracts/pi-session.js";
import { PI_BROWSER_SESSION_SCHEMA } from "../contracts/pi-session.js";

const BROWSER_SESSION_NAME = "Project Koios control console";
const TRUNCATION_MARKER = "…[truncated]";

export interface PiBrowserSessionConfig {
  maxPromptCharacters: number;
  maxEventCharacters: number;
  maxTranscriptEntries: number;
  maxSessions: number;
}

type SessionHandle = Pick<
  AgentSession,
  | "abort"
  | "dispose"
  | "isStreaming"
  | "model"
  | "prompt"
  | "sessionId"
  | "sessionManager"
  | "sessionName"
  | "subscribe"
  | "thinkingLevel"
>;

export interface PiBrowserSessionProvider {
  create(): Promise<SessionHandle>;
  resume(sessionId: string): Promise<SessionHandle>;
  list(signal?: AbortSignal): Promise<PiBrowserSessionSummary[]>;
}

export class PiBrowserSessionError extends Error {}
export class PiBrowserSessionBusyError extends PiBrowserSessionError {}
export class PiBrowserSessionNotFoundError extends PiBrowserSessionError {}

function boundedText(value: string, maximum: number): string {
  if (value.length <= maximum) return value;
  if (maximum <= TRUNCATION_MARKER.length) {
    return TRUNCATION_MARKER.slice(0, maximum);
  }
  const retained = maximum - TRUNCATION_MARKER.length;
  return value.slice(0, retained) + TRUNCATION_MARKER;
}

function boundedJson(value: unknown, maximum: number): string {
  try {
    const serialized = JSON.stringify(value);
    return typeof serialized === "string"
      ? boundedText(serialized, maximum)
      : "[unserializable]";
  } catch {
    return "[unserializable]";
  }
}

function textContent(
  content: unknown,
  maximum: number,
): PiTranscriptContent[] {
  if (typeof content === "string") {
    return [{ type: "text", text: boundedText(content, maximum) }];
  }
  if (!Array.isArray(content)) return [];
  const projected: PiTranscriptContent[] = [];
  let remaining = maximum;
  for (const block of content.slice(0, 100)) {
    if (!block || typeof block !== "object" || remaining <= 0) continue;
    const candidate = block as Record<string, unknown>;
    if (candidate.type === "text" && typeof candidate.text === "string") {
      const text = boundedText(candidate.text, remaining);
      projected.push({ type: "text", text });
      remaining -= text.length;
    } else if (candidate.type === "image" && typeof candidate.mimeType === "string") {
      projected.push({ type: "image", mimeType: boundedText(candidate.mimeType, remaining) });
      remaining -= Math.min(candidate.mimeType.length, remaining);
    } else if (
      candidate.type === "toolCall" &&
      typeof candidate.id === "string" &&
      typeof candidate.name === "string"
    ) {
      const argumentsJson = boundedJson(candidate.arguments, remaining);
      projected.push({
        type: "tool-call",
        id: boundedText(candidate.id, maximum),
        name: boundedText(candidate.name, maximum),
        argumentsJson,
      });
      remaining -= argumentsJson.length;
    }
  }
  return projected;
}

export function projectPiSessionEntry(
  entry: ReturnType<SessionManager["getBranch"]>[number],
  maximumCharacters: number,
): PiTranscriptEntry | undefined {
  if (entry.type === "compaction") {
    return {
      id: entry.id,
      role: "notice",
      timestamp: entry.timestamp,
      content: [{ type: "text", text: boundedText(entry.summary, maximumCharacters) }],
    };
  }
  if (entry.type === "branch_summary") {
    return {
      id: entry.id,
      role: "notice",
      timestamp: entry.timestamp,
      content: [{ type: "text", text: boundedText(entry.summary, maximumCharacters) }],
    };
  }
  if (entry.type === "custom_message") {
    if (!entry.display) return undefined;
    return {
      id: entry.id,
      role: "custom",
      timestamp: entry.timestamp,
      content: textContent(entry.content, maximumCharacters),
    };
  }
  if (entry.type !== "message") return undefined;

  const message = entry.message as Record<string, unknown>;
  const role = message.role;
  if (role === "system") return undefined;
  if (role === "user") {
    return {
      id: entry.id,
      role: "user",
      timestamp: entry.timestamp,
      content: textContent(message.content, maximumCharacters),
    };
  }
  if (role === "assistant") {
    return {
      id: entry.id,
      role: "assistant",
      timestamp: entry.timestamp,
      content: textContent(message.content, maximumCharacters),
    };
  }
  if (role === "toolResult") {
    return {
      id: entry.id,
      role: "tool",
      timestamp: entry.timestamp,
      content: textContent(message.content, maximumCharacters),
      tool: {
        callId: typeof message.toolCallId === "string"
          ? boundedText(message.toolCallId, maximumCharacters)
          : "unknown",
        name: typeof message.toolName === "string"
          ? boundedText(message.toolName, maximumCharacters)
          : "unknown",
        isError: message.isError === true,
      },
    };
  }
  if (role === "bashExecution") {
    const command = typeof message.command === "string" ? message.command : "";
    const output = typeof message.output === "string" ? message.output : "";
    return {
      id: entry.id,
      role: "tool",
      timestamp: entry.timestamp,
      content: [{
        type: "text",
        text: boundedText(`$ ${command}\n${output}`, maximumCharacters),
      }],
      tool: {
        callId: entry.id,
        name: "bash",
        isError: typeof message.exitCode === "number" && message.exitCode !== 0,
      },
    };
  }
  if (role === "custom" && message.display === true) {
    return {
      id: entry.id,
      role: "custom",
      timestamp: entry.timestamp,
      content: textContent(message.content, maximumCharacters),
    };
  }
  return undefined;
}

export function projectPiTranscript(
  sessionManager: Pick<SessionManager, "getBranch">,
  config: Pick<PiBrowserSessionConfig, "maxEventCharacters" | "maxTranscriptEntries">,
): PiTranscriptEntry[] {
  const branch = sessionManager.getBranch();
  const projected: PiTranscriptEntry[] = [];
  for (let index = branch.length - 1; index >= 0; index -= 1) {
    const entry = branch[index];
    if (!entry) continue;
    const transcriptEntry = projectPiSessionEntry(entry, config.maxEventCharacters);
    if (transcriptEntry) projected.unshift(transcriptEntry);
    if (projected.length >= config.maxTranscriptEntries) break;
  }
  return projected;
}

function activeSession(
  session: SessionHandle,
  config: PiBrowserSessionConfig,
): PiBrowserActiveSession {
  return {
    id: session.sessionId,
    name: session.sessionName ?? BROWSER_SESSION_NAME,
    provider: session.model?.provider ?? "unavailable",
    model: session.model?.id ?? "unavailable",
    thinkingLevel: session.thinkingLevel,
    busy: session.isStreaming,
    transcript: projectPiTranscript(session.sessionManager, config),
  };
}

function projectEvent(
  event: AgentSessionEvent,
  maximumCharacters: number,
): PiBrowserSessionStreamEvent | undefined {
  if (
    event.type === "message_update" &&
    event.assistantMessageEvent.type === "text_delta"
  ) {
    return {
      event: "text",
      data: { delta: boundedText(event.assistantMessageEvent.delta, maximumCharacters) },
    };
  }
  if (event.type === "entry_appended") {
    const entry = projectPiSessionEntry(event.entry, maximumCharacters);
    return entry ? { event: "transcript", data: { entry } } : undefined;
  }
  if (event.type === "tool_execution_start") {
    return {
      event: "tool-start",
      data: {
        callId: boundedText(event.toolCallId, maximumCharacters),
        name: boundedText(event.toolName, maximumCharacters),
        argumentsJson: boundedJson(event.args, maximumCharacters),
      },
    };
  }
  if (event.type === "tool_execution_update") {
    return {
      event: "tool-update",
      data: {
        callId: boundedText(event.toolCallId, maximumCharacters),
        name: boundedText(event.toolName, maximumCharacters),
        resultJson: boundedJson(event.partialResult, maximumCharacters),
      },
    };
  }
  if (event.type === "tool_execution_end") {
    return {
      event: "tool-end",
      data: {
        callId: boundedText(event.toolCallId, maximumCharacters),
        name: boundedText(event.toolName, maximumCharacters),
        resultJson: boundedJson(event.result, maximumCharacters),
        isError: event.isError,
        ...(event.durationMs === undefined ? {} : { durationMs: event.durationMs }),
      },
    };
  }
  if (event.type === "queue_update") {
    return {
      event: "queue",
      data: { steering: event.steering.length, followUp: event.followUp.length },
    };
  }
  if (event.type === "auto_retry_start") {
    return {
      event: "retry",
      data: {
        attempt: event.attempt,
        maxAttempts: event.maxAttempts,
        delayMs: event.delayMs,
        message: boundedText(event.errorMessage, maximumCharacters),
      },
    };
  }
  if (event.type === "agent_settled") {
    return { event: "settled", data: { aborted: event.aborted } };
  }
  return undefined;
}

export class PiSdkBrowserSessionProvider implements PiBrowserSessionProvider {
  public constructor(
    private readonly cwd: string,
    private readonly sessionDirectory?: string,
    private readonly sessionFactory?: (sessionManager: SessionManager) => Promise<SessionHandle>,
    private readonly agentDirectory: string = getAgentDir(),
    private readonly customTools: ToolDefinition[] = [],
  ) {}

  public async create(): Promise<SessionHandle> {
    const manager = SessionManager.create(this.cwd, this.sessionDirectory);
    manager.appendSessionInfo(BROWSER_SESSION_NAME);
    return this.createAgent(manager);
  }

  public async resume(sessionId: string): Promise<SessionHandle> {
    const sessionPath = SessionManager.findById(
      this.cwd,
      sessionId,
      this.sessionDirectory,
    );
    if (!sessionPath) throw new PiBrowserSessionNotFoundError("Pi session does not exist");
    const manager = SessionManager.open(sessionPath, this.sessionDirectory);
    if (
      manager.getCwd() !== this.cwd ||
      manager.getSessionName() !== BROWSER_SESSION_NAME
    ) {
      throw new PiBrowserSessionNotFoundError("Pi session is not browser-owned");
    }
    return this.createAgent(manager);
  }

  public async list(signal?: AbortSignal): Promise<PiBrowserSessionSummary[]> {
    const sessions = await SessionManager.list(
      this.cwd,
      this.sessionDirectory,
      undefined,
      signal,
    );
    return sessions
      .filter(session => session.cwd === this.cwd && session.name === BROWSER_SESSION_NAME)
      .map(session => ({
        id: session.id,
        name: session.name ?? BROWSER_SESSION_NAME,
        created: session.created.toISOString(),
        modified: session.modified.toISOString(),
        messageCount: session.messageCount,
        firstMessage: session.firstMessage,
      }));
  }

  private async createAgent(sessionManager: SessionManager): Promise<SessionHandle> {
    if (this.sessionFactory) return this.sessionFactory(sessionManager);
    const settingsManager = SettingsManager.create(this.cwd, this.agentDirectory);
    const resourceLoader = new DefaultResourceLoader({
      cwd: this.cwd,
      agentDir: this.agentDirectory,
      settingsManager,
      noExtensions: true,
      noSkills: true,
      noPromptTemplates: true,
      noThemes: true,
    });
    await resourceLoader.reload();
    const { session } = await createAgentSession({
      cwd: this.cwd,
      agentDir: this.agentDirectory,
      resourceLoader,
      sessionManager,
      settingsManager,
      tools: this.customTools.map(tool => tool.name),
      customTools: this.customTools,
    });
    return session;
  }
}

export interface PiBrowserSessionService {
  snapshot(signal?: AbortSignal): Promise<PiBrowserSessionSnapshot>;
  list(signal?: AbortSignal): Promise<PiBrowserSessionSummary[]>;
  create(): Promise<PiBrowserSessionSnapshot>;
  resume(sessionId: string): Promise<PiBrowserSessionSnapshot>;
  prompt(
    text: string,
    sink: (event: PiBrowserSessionStreamEvent) => void,
  ): Promise<void>;
  abort(): Promise<PiBrowserSessionSnapshot>;
  dispose(): void;
}

export class PiBrowserSessionController implements PiBrowserSessionService {
  private active: SessionHandle | undefined;
  private promptActive = false;

  public constructor(
    private readonly provider: PiBrowserSessionProvider,
    private readonly config: PiBrowserSessionConfig,
  ) {}

  public async list(signal?: AbortSignal): Promise<PiBrowserSessionSummary[]> {
    return (await this.provider.list(signal))
      .slice(0, this.config.maxSessions)
      .map(session => ({
        ...session,
        id: boundedText(session.id, this.config.maxEventCharacters),
        name: boundedText(session.name, this.config.maxEventCharacters),
        firstMessage: boundedText(session.firstMessage, this.config.maxEventCharacters),
      }));
  }

  public async snapshot(signal?: AbortSignal): Promise<PiBrowserSessionSnapshot> {
    const available = await this.list(signal);
    return {
      schema: PI_BROWSER_SESSION_SCHEMA,
      limits: {
        maxPromptCharacters: this.config.maxPromptCharacters,
        maxTranscriptEntries: this.config.maxTranscriptEntries,
      },
      active: this.active ? activeSession(this.active, this.config) : null,
      available,
    };
  }

  public async create(): Promise<PiBrowserSessionSnapshot> {
    this.assertReplaceable();
    return this.replace(await this.provider.create());
  }

  public async resume(sessionId: string): Promise<PiBrowserSessionSnapshot> {
    if (!sessionId) throw new PiBrowserSessionNotFoundError("Pi session id is required");
    this.assertReplaceable();
    return this.replace(await this.provider.resume(sessionId));
  }

  public async prompt(
    text: string,
    sink: (event: PiBrowserSessionStreamEvent) => void,
  ): Promise<void> {
    const session = this.active;
    if (!session) throw new PiBrowserSessionNotFoundError("No active Pi session");
    if (!text.trim()) throw new PiBrowserSessionError("Prompt must not be empty");
    if (text.length > this.config.maxPromptCharacters) {
      throw new PiBrowserSessionError("Prompt exceeds the configured limit");
    }
    if (this.promptActive || session.isStreaming) {
      throw new PiBrowserSessionBusyError("Pi session is busy");
    }

    this.promptActive = true;
    let streamedCharacters = 0;
    let overflow: PiBrowserSessionError | undefined;
    sink({
      event: "session",
      data: { ...activeSession(session, this.config), busy: true },
    });
    const unsubscribe = session.subscribe(event => {
      if (
        event.type === "message_update" &&
        event.assistantMessageEvent.type === "text_delta"
      ) {
        streamedCharacters += event.assistantMessageEvent.delta.length;
        if (streamedCharacters > this.config.maxEventCharacters) {
          overflow = new PiBrowserSessionError("Assistant response exceeds the configured limit");
          void session.abort();
          return;
        }
      }
      const projected = projectEvent(event, this.config.maxEventCharacters);
      if (projected) sink(projected);
    });
    try {
      await session.prompt(text, { source: "interactive" });
      if (overflow) throw overflow;
    } finally {
      unsubscribe();
      this.promptActive = false;
    }
  }

  public async abort(): Promise<PiBrowserSessionSnapshot> {
    if (!this.active) throw new PiBrowserSessionNotFoundError("No active Pi session");
    await this.active.abort();
    return this.snapshot();
  }

  public dispose(): void {
    this.active?.dispose();
    this.active = undefined;
    this.promptActive = false;
  }

  private assertReplaceable(): void {
    if (this.promptActive || this.active?.isStreaming) {
      throw new PiBrowserSessionBusyError("Pi session is busy");
    }
  }

  private async replace(next: SessionHandle): Promise<PiBrowserSessionSnapshot> {
    const previous = this.active;
    this.active = next;
    previous?.dispose();
    return this.snapshot();
  }
}
