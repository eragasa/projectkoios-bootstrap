import type { CollaborationSnapshot } from "@projectkoios/core/control/console/contracts/collaboration";
import type {
  EditableDevelopmentTask,
  TaskEditResult,
  TaskEditSnapshot,
  TaskProjectSnapshot,
  TaskSnapshot,
} from "@projectkoios/core/control/console/contracts/tasks";
import type { OpenUIStreamEvent } from "@projectkoios/core/control/console/contracts/events";
import type {
  PiBrowserSessionSnapshot,
  PiBrowserSessionStreamEvent,
} from "@projectkoios/core/control/console/contracts/pi-session";

async function getJson<T>(url: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(url, {
    ...(signal ? { signal } : {}),
    credentials: "same-origin",
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => undefined)) as
      | { error?: string }
      | undefined;
    throw new Error(body?.error ?? `${response.status} ${response.statusText}`);
  }
  return (await response.json()) as T;
}

export function getProject(signal?: AbortSignal): Promise<TaskProjectSnapshot> {
  return getJson("/api/project", signal);
}

export function getTask(id: string, signal?: AbortSignal): Promise<TaskSnapshot> {
  return getJson(`/api/task?task=${encodeURIComponent(id)}`, signal);
}

export function getEditableTask(
  id: string,
  signal?: AbortSignal,
): Promise<TaskEditSnapshot> {
  return getJson(`/api/task/edit?task=${encodeURIComponent(id)}`, signal);
}

export function editTask(
  taskId: string,
  sourceDigest: string,
  task: EditableDevelopmentTask,
): Promise<TaskEditResult> {
  return postJson("/api/task/edit", { taskId, sourceDigest, task });
}

export function getCollaboration(signal?: AbortSignal): Promise<CollaborationSnapshot> {
  return getJson("/api/collaboration", signal);
}

async function postJson<T>(url: string, body?: unknown): Promise<T> {
  const response = await fetch(url, {
    method: "POST",
    credentials: "same-origin",
    ...(body === undefined
      ? {}
      : {
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }),
  });
  if (!response.ok) {
    const payload = (await response.json().catch(() => undefined)) as
      | { error?: string }
      | undefined;
    throw new Error(payload?.error ?? `${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

async function streamEvents<T>(
  url: string,
  init: RequestInit,
  onEvent: (event: T) => void,
): Promise<void> {
  const response = await fetch(url, {
    ...init,
    credentials: "same-origin",
    headers: { Accept: "text/event-stream", ...init.headers },
  });
  if (!response.ok || !response.body) {
    throw new Error(`${response.status} ${response.statusText}`);
  }

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += value;
    let boundary = buffer.indexOf("\n\n");
    while (boundary >= 0) {
      const frame = buffer.slice(0, boundary);
      buffer = buffer.slice(boundary + 2);
      const eventName = frame
        .split("\n")
        .find(line => line.startsWith("event: "))
        ?.slice(7);
      const data = frame
        .split("\n")
        .find(line => line.startsWith("data: "))
        ?.slice(6);
      if (eventName && data) {
        onEvent({ event: eventName, data: JSON.parse(data) } as T);
      }
      boundary = buffer.indexOf("\n\n");
    }
  }
}

export function getPiSession(signal?: AbortSignal): Promise<PiBrowserSessionSnapshot> {
  return getJson("/api/pi/session", signal);
}

export function createPiSession(): Promise<PiBrowserSessionSnapshot> {
  return postJson("/api/pi/session", { action: "create" });
}

export function resumePiSession(sessionId: string): Promise<PiBrowserSessionSnapshot> {
  return postJson("/api/pi/session", { action: "resume", sessionId });
}

export function abortPiSession(): Promise<PiBrowserSessionSnapshot> {
  return postJson("/api/pi/session/abort");
}

export function streamPiPrompt(
  text: string,
  onEvent: (event: PiBrowserSessionStreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  return streamEvents(
    "/api/pi/session/prompt",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
      ...(signal ? { signal } : {}),
    },
    onEvent,
  );
}

export function streamOpenUI(
  slug: string,
  onEvent: (event: OpenUIStreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  return streamEvents(
    `/api/task/openui?task=${encodeURIComponent(slug)}`,
    { ...(signal ? { signal } : {}) },
    onEvent,
  );
}
