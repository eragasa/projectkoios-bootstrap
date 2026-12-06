import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import type {
  PiBrowserSessionSnapshot,
  PiBrowserSessionStreamEvent,
  PiTranscriptEntry,
} from "@projectkoios/core/control/console/contracts/pi-session";
import {
  abortPiSession,
  createPiSession,
  getPiSession,
  resumePiSession,
  streamPiPrompt,
} from "./client.js";

function entryText(entry: PiTranscriptEntry): string {
  return entry.content
    .filter((block): block is Extract<typeof block, { type: "text" }> => block.type === "text")
    .map(block => block.text)
    .join("\n");
}

function openUiCandidate(entry: PiTranscriptEntry): string | undefined {
  if (entry.role !== "assistant") return undefined;
  const text = entryText(entry);
  const fenced = /```(?:openui)?\s*\n([\s\S]*?)\n```/i.exec(text)?.[1];
  if (fenced && /^\s*root\s*=/m.test(fenced)) return fenced;
  const root = text.search(/(^|\n)\s*root\s*=/m);
  return root >= 0 ? text.slice(root).trim() : undefined;
}

function TranscriptEntry({
  entry,
  onOpenUI,
}: {
  entry: PiTranscriptEntry;
  onOpenUI: (response: string) => void;
}) {
  const openui = openUiCandidate(entry);
  return (
    <article className={`pi-transcript-entry role-${entry.role}`}>
      <header>
        <strong>{entry.role === "tool" ? entry.tool?.name ?? "tool" : entry.role}</strong>
        <time>{new Date(entry.timestamp).toLocaleString()}</time>
      </header>
      {entry.content.map((block, index) => {
        if (block.type === "text") return <pre key={index}>{block.text}</pre>;
        if (block.type === "image") {
          return <p className="pi-image-placeholder" key={index}>Image: {block.mimeType}</p>;
        }
        return (
          <details key={index}>
            <summary>Tool call: {block.name}</summary>
            <pre>{block.argumentsJson}</pre>
          </details>
        );
      })}
      {entry.tool && <small>{entry.tool.isError ? "Tool failed" : "Tool completed"}</small>}
      {openui && (
        <button className="text-button" type="button" onClick={() => onOpenUI(openui)}>
          Render contained OpenUI
        </button>
      )}
    </article>
  );
}

export function PiSessionView() {
  const [snapshot, setSnapshot] = useState<PiBrowserSessionSnapshot>();
  const [prompt, setPrompt] = useState("");
  const [running, setRunning] = useState(false);
  const [streamingText, setStreamingText] = useState("");
  const [activity, setActivity] = useState<string[]>([]);
  const [error, setError] = useState<string>();
  const [openui, setOpenui] = useState<string>();
  const request = useRef<AbortController | undefined>(undefined);
  const frame = useRef<HTMLIFrameElement>(null);
  const openuiRef = useRef<string | undefined>(undefined);

  const refresh = useCallback(async (signal?: AbortSignal) => {
    setSnapshot(await getPiSession(signal));
  }, []);

  useEffect(() => {
    const abort = new AbortController();
    void refresh(abort.signal).catch(reason => {
      if (!abort.signal.aborted) setError(String(reason));
    });
    return () => {
      abort.abort();
      request.current?.abort();
    };
  }, [refresh]);

  openuiRef.current = openui;

  useEffect(() => {
    if (!openui) return;
    frame.current?.contentWindow?.postMessage(
      { type: "render", response: openui, streaming: false },
      "*",
    );
  }, [openui]);

  useEffect(() => {
    const receive = (event: MessageEvent<unknown>): void => {
      const response = openuiRef.current;
      if (
        response &&
        event.source === frame.current?.contentWindow &&
        event.data &&
        typeof event.data === "object" &&
        (event.data as { type?: unknown }).type === "renderer-ready"
      ) {
        frame.current?.contentWindow?.postMessage(
          { type: "render", response, streaming: false },
          "*",
        );
      }
    };
    window.addEventListener("message", receive);
    return () => window.removeEventListener("message", receive);
  }, []);

  const replaceSession = async (
    operation: () => Promise<PiBrowserSessionSnapshot>,
  ): Promise<void> => {
    setError(undefined);
    try {
      setSnapshot(await operation());
      setStreamingText("");
      setActivity([]);
    } catch (reason) {
      setError(String(reason));
    }
  };

  const recordEvent = (event: PiBrowserSessionStreamEvent): void => {
    if (event.event === "session") {
      setSnapshot(current => current ? { ...current, active: event.data } : current);
    } else if (event.event === "text") {
      setStreamingText(current => current + event.data.delta);
    } else if (event.event === "transcript") {
      setSnapshot(current => {
        if (!current?.active) return current;
        const transcript = current.active.transcript.some(item => item.id === event.data.entry.id)
          ? current.active.transcript
          : [...current.active.transcript, event.data.entry].slice(
            -current.limits.maxTranscriptEntries,
          );
        return { ...current, active: { ...current.active, transcript } };
      });
    } else if (event.event === "tool-start") {
      setActivity(current => [...current, `Started ${event.data.name}`].slice(-100));
    } else if (event.event === "tool-update") {
      setActivity(current => [...current, `Updated ${event.data.name}`].slice(-100));
    } else if (event.event === "tool-end") {
      setActivity(current => [
        ...current,
        `${event.data.name} ${event.data.isError ? "failed" : "completed"}`,
      ].slice(-100));
    } else if (event.event === "retry") {
      setActivity(current => [
        ...current,
        `Retry ${event.data.attempt}/${event.data.maxAttempts}: ${event.data.message}`,
      ].slice(-100));
    } else if (event.event === "settled") {
      setStreamingText("");
      setActivity(current => [
        ...current,
        event.data.aborted ? "Session aborted" : "Session settled",
      ].slice(-100));
    } else if (event.event === "error") {
      setError(event.data.message);
    }
  };

  const submit = (event: FormEvent): void => {
    event.preventDefault();
    const text = prompt.trim();
    if (!text || running || !snapshot?.active) return;
    request.current?.abort();
    const abort = new AbortController();
    request.current = abort;
    setError(undefined);
    setRunning(true);
    setStreamingText("");
    setActivity([]);
    void streamPiPrompt(text, recordEvent, abort.signal)
      .then(() => refresh())
      .catch(reason => {
        if (!abort.signal.aborted) setError(String(reason));
      })
      .finally(() => {
        if (request.current === abort) request.current = undefined;
        setRunning(false);
      });
    setPrompt("");
  };

  const abort = (): void => {
    setError(undefined);
    void abortPiSession().then(setSnapshot).catch(reason => setError(String(reason)));
  };
  const busy = running || snapshot?.active?.busy === true;

  return (
    <section className="pi-session-layout">
      <div className="pi-session-main">
        <article className="panel pi-session-toolbar">
          <div>
            <p className="eyebrow">Pi-native persistence</p>
            <h3>{snapshot?.active?.name ?? "No browser session selected"}</h3>
            {snapshot?.active && (
              <p>{snapshot.active.provider}/{snapshot.active.model} · {snapshot.active.thinkingLevel}</p>
            )}
          </div>
          <div className="pi-session-actions">
            <button type="button" onClick={() => void replaceSession(createPiSession)} disabled={busy}>
              New session
            </button>
            <button type="button" onClick={abort} disabled={!snapshot?.active || !busy}>
              Abort
            </button>
          </div>
        </article>

        {error && <p className="inline-warning">{error}</p>}

        <section className="pi-transcript" aria-live="polite">
          {(snapshot?.active?.transcript ?? []).map(entry => (
            <TranscriptEntry entry={entry} key={entry.id} onOpenUI={setOpenui} />
          ))}
          {streamingText && (
            <article className="pi-transcript-entry role-assistant streaming">
              <header><strong>assistant</strong><span>streaming</span></header>
              <pre>{streamingText}</pre>
            </article>
          )}
          {!snapshot?.active && (
            <p className="empty-state">Create a new browser-owned Pi session or resume one below.</p>
          )}
        </section>

        <form className="pi-prompt" onSubmit={submit}>
          <textarea
            value={prompt}
            maxLength={snapshot?.limits.maxPromptCharacters}
            onChange={event => setPrompt(event.target.value)}
            placeholder="Prompt the active Pi session"
            disabled={!snapshot?.active || busy}
          />
          <button type="submit" disabled={!snapshot?.active || busy || !prompt.trim()}>
            {running ? "Running…" : "Send"}
          </button>
        </form>
      </div>

      <aside className="pi-session-side">
        <article className="panel">
          <div className="panel-heading">
            <div><p className="eyebrow">Browser-owned only</p><h3>Resume session</h3></div>
            <button className="text-button" type="button" onClick={() => void refresh()}>Refresh</button>
          </div>
          {(snapshot?.available ?? []).map(session => (
            <button
              className="pi-session-choice"
              type="button"
              key={session.id}
              disabled={busy || session.id === snapshot?.active?.id}
              onClick={() => void replaceSession(() => resumePiSession(session.id))}
            >
              <strong>{session.firstMessage || session.name}</strong>
              <small>{session.messageCount} messages · {new Date(session.modified).toLocaleString()}</small>
            </button>
          ))}
          {snapshot && snapshot.available.length === 0 && (
            <p className="empty-state">No persisted browser-owned sessions exist yet.</p>
          )}
        </article>

        <article className="panel">
          <p className="eyebrow">Ordered runtime events</p>
          <h3>Activity</h3>
          {activity.map((item, index) => <p className="pi-activity" key={`${index}:${item}`}>{item}</p>)}
          {activity.length === 0 && <p className="empty-state">No current activity.</p>}
        </article>
      </aside>

      {openui && (
        <section className="panel pi-session-openui">
          <div className="panel-heading">
            <div><p className="eyebrow">Existing assistant response</p><h3>Contained OpenUI</h3></div>
            <button className="text-button" type="button" onClick={() => setOpenui(undefined)}>Close</button>
          </div>
          <iframe
            ref={frame}
            src="/renderer.html"
            sandbox="allow-scripts"
            referrerPolicy="no-referrer"
            title="Assistant-produced OpenUI"
            onLoad={() => frame.current?.contentWindow?.postMessage(
              { type: "render", response: openui, streaming: false },
              "*",
            )}
          />
        </section>
      )}
    </section>
  );
}
