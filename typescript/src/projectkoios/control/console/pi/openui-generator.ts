import {
  createAgentSession,
  DefaultResourceLoader,
  getAgentDir,
  SessionManager,
  SettingsManager,
} from "@earendil-works/pi-coding-agent";
import type { TaskSnapshot } from "../contracts/tasks.js";
import type { OpenUIStreamEvent } from "../contracts/events.js";
import { controlConsoleOpenUISystemPrompt } from "../openui/library.js";

export interface PiOpenUIConfig {
  maxResponseCharacters: number;
  maxRetries: number;
}

export type OpenUIEventSink = (event: OpenUIStreamEvent) => void;

export interface OpenUIGenerator {
  generate(snapshot: TaskSnapshot, sink: OpenUIEventSink, signal?: AbortSignal): Promise<void>;
}

export function appendBoundedResponse(
  response: string,
  delta: string,
  maxResponseCharacters: number,
): string {
  const next = response + delta;
  if (next.length > maxResponseCharacters) {
    throw new Error("OpenUI response exceeded the configured limit");
  }
  return next;
}

export interface OpenUISessionScope {
  cwd: string;
  agentDir: string;
  sessionManager: SessionManager;
}

export function openUISessionScope(
  cwd: string,
  agentDirectory: string,
): OpenUISessionScope {
  return {
    cwd,
    agentDir: agentDirectory,
    sessionManager: SessionManager.inMemory(cwd),
  };
}

export async function withDisposedSession<T extends { dispose(): void }>(
  session: T,
  operation: (session: T) => Promise<void>,
): Promise<void> {
  try {
    await operation(session);
  } finally {
    session.dispose();
  }
}

export class PiOpenUIGenerator implements OpenUIGenerator {
  public constructor(
    private readonly cwd: string,
    private readonly config: PiOpenUIConfig,
    private readonly agentDirectory: string = getAgentDir(),
  ) {}

  public async generate(
    snapshot: TaskSnapshot,
    sink: OpenUIEventSink,
    signal?: AbortSignal,
  ): Promise<void> {
    const settingsManager = SettingsManager.inMemory({
      compaction: { enabled: false },
      retry: { enabled: this.config.maxRetries > 0, maxRetries: this.config.maxRetries },
    });
    const resourceLoader = new DefaultResourceLoader({
      cwd: this.cwd,
      agentDir: this.agentDirectory,
      settingsManager,
      noExtensions: true,
      noSkills: true,
      noPromptTemplates: true,
      noThemes: true,
      noContextFiles: true,
      systemPrompt: controlConsoleOpenUISystemPrompt,
    });
    await resourceLoader.reload();
    const { session } = await createAgentSession({
      ...openUISessionScope(this.cwd, this.agentDirectory),
      resourceLoader,
      settingsManager,
      tools: [],
    });

    await withDisposedSession(session, async activeSession => {
      let response = "";
      let overflow: Error | undefined;
      const abort = (): void => {
        void activeSession.abort();
      };
      signal?.addEventListener("abort", abort, { once: true });
      const unsubscribe = activeSession.subscribe(event => {
        if (
          event.type === "message_update" &&
          event.assistantMessageEvent.type === "text_delta"
        ) {
          if (overflow) return;
          const delta = event.assistantMessageEvent.delta;
          try {
            response = appendBoundedResponse(
              response,
              delta,
              this.config.maxResponseCharacters,
            );
          } catch (error) {
            overflow = error instanceof Error ? error : new Error(String(error));
            void activeSession.abort();
            return;
          }
          sink({ event: "text", data: { delta } });
        } else if (event.type === "agent_settled") {
          sink({ event: "settled", data: { aborted: event.aborted } });
        }
      });

      try {
        const model = activeSession.model;
        sink({
          event: "ready",
          data: {
            model: model?.id ?? "unknown",
            provider: model?.provider ?? "unknown",
          },
        });
        await activeSession.prompt(
          "Render this exact task snapshot as a read-only dashboard. Do not add facts.\n\n" +
            JSON.stringify(snapshot),
        );
        if (overflow) throw overflow;
        const text = activeSession.getLastAssistantText() ?? response;
        sink({ event: "message", data: { text } });
      } finally {
        signal?.removeEventListener("abort", abort);
        unsubscribe();
      }
    });
  }
}
