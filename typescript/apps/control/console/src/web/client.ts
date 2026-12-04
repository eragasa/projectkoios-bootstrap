import type {
  TaskProjectSnapshot,
  TaskSnapshot,
} from "@projectkoios/core/control/console/contracts/tasks";
import type { OpenUIStreamEvent } from "@projectkoios/core/control/console/contracts/events";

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

export function getTask(slug: string, signal?: AbortSignal): Promise<TaskSnapshot> {
  return getJson(`/api/tasks/${encodeURIComponent(slug)}`, signal);
}

export async function streamOpenUI(
  slug: string,
  onEvent: (event: OpenUIStreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const response = await fetch(`/api/tasks/${encodeURIComponent(slug)}/openui`, {
    ...(signal ? { signal } : {}),
    credentials: "same-origin",
    headers: { Accept: "text/event-stream" },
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
        onEvent({ event: eventName, data: JSON.parse(data) } as OpenUIStreamEvent);
      }
      boundary = buffer.indexOf("\n\n");
    }
  }
}
