export const PI_BROWSER_SESSION_SCHEMA = "projectkoios.control.pi-browser-session:1";

export type PiTranscriptContent =
  | { type: "text"; text: string }
  | { type: "image"; mimeType: string }
  | { type: "tool-call"; id: string; name: string; argumentsJson: string };

export interface PiTranscriptEntry {
  id: string;
  role: "user" | "assistant" | "tool" | "notice" | "custom";
  timestamp: string;
  content: PiTranscriptContent[];
  tool?: {
    callId: string;
    name: string;
    isError: boolean;
  };
}

export interface PiBrowserSessionSummary {
  id: string;
  name: string;
  created: string;
  modified: string;
  messageCount: number;
  firstMessage: string;
}

export interface PiBrowserActiveSession {
  id: string;
  name: string;
  provider: string;
  model: string;
  thinkingLevel: string;
  busy: boolean;
  transcript: PiTranscriptEntry[];
}

export interface PiBrowserSessionSnapshot {
  schema: typeof PI_BROWSER_SESSION_SCHEMA;
  limits: {
    maxPromptCharacters: number;
    maxTranscriptEntries: number;
  };
  active: PiBrowserActiveSession | null;
  available: PiBrowserSessionSummary[];
}

export type PiBrowserSessionStreamEvent =
  | {
      event: "session";
      data: PiBrowserActiveSession;
    }
  | {
      event: "text";
      data: { delta: string };
    }
  | {
      event: "transcript";
      data: { entry: PiTranscriptEntry };
    }
  | {
      event: "tool-start";
      data: { callId: string; name: string; argumentsJson: string };
    }
  | {
      event: "tool-update";
      data: { callId: string; name: string; resultJson: string };
    }
  | {
      event: "tool-end";
      data: {
        callId: string;
        name: string;
        resultJson: string;
        isError: boolean;
        durationMs?: number;
      };
    }
  | {
      event: "queue";
      data: { steering: number; followUp: number };
    }
  | {
      event: "retry";
      data: { attempt: number; maxAttempts: number; delayMs: number; message: string };
    }
  | {
      event: "settled";
      data: { aborted: boolean };
    }
  | {
      event: "error";
      data: { message: string };
    };
