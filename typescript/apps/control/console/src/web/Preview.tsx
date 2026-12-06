import { useEffect, useRef, useState } from "react";
import type { OpenUIStreamEvent } from "@projectkoios/core/control/console/contracts/events";
import type { TaskSnapshot } from "@projectkoios/core/control/console/contracts/tasks";
import { getTask, streamOpenUI } from "./client.js";

function taskSlug(): string | undefined {
  return new URLSearchParams(window.location.search).get("task") ?? undefined;
}

export function Preview() {
  const slug = taskSlug();
  const frame = useRef<HTMLIFrameElement>(null);
  const generationAbort = useRef<AbortController | undefined>(undefined);
  const responseRef = useRef("");
  const streamingRef = useRef(false);
  const [task, setTask] = useState<TaskSnapshot>();
  const [status, setStatus] = useState("Ready");
  const [response, setResponse] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string>();

  useEffect(() => {
    if (!slug) {
      setError("No task was selected.");
      return;
    }
    const abort = new AbortController();
    void getTask(slug, abort.signal).then(setTask).catch(reason => setError(String(reason)));
    return () => abort.abort();
  }, [slug]);

  responseRef.current = response;
  streamingRef.current = streaming;

  useEffect(() => {
    frame.current?.contentWindow?.postMessage({ type: "render", response, streaming }, "*");
  }, [response, streaming]);

  useEffect(() => {
    const receive = (event: MessageEvent<unknown>): void => {
      if (
        event.source === frame.current?.contentWindow &&
        event.data &&
        typeof event.data === "object" &&
        (event.data as { type?: unknown }).type === "renderer-ready"
      ) {
        frame.current?.contentWindow?.postMessage(
          {
            type: "render",
            response: responseRef.current,
            streaming: streamingRef.current,
          },
          "*",
        );
      }
    };
    window.addEventListener("message", receive);
    return () => window.removeEventListener("message", receive);
  }, []);

  useEffect(
    () => () => {
      generationAbort.current?.abort();
    },
    [],
  );

  const generate = (): void => {
    if (!slug || streaming) return;
    generationAbort.current?.abort();
    const abort = new AbortController();
    generationAbort.current = abort;
    setError(undefined);
    setResponse("");
    setStreaming(true);
    setStatus("Starting Pi session…");
    void streamOpenUI(
      slug,
      (event: OpenUIStreamEvent) => {
        if (event.event === "ready") {
          setStatus(`Generating with ${event.data.provider}/${event.data.model}`);
        } else if (event.event === "text") {
          setResponse(current => current + event.data.delta);
        } else if (event.event === "message") {
          setResponse(event.data.text);
        } else if (event.event === "settled") {
          setStatus(event.data.aborted ? "Generation stopped" : "Generation complete");
        } else if (event.event === "error") {
          setError(event.data.message);
        }
      },
      abort.signal,
    )
      .catch(reason => {
        if (!abort.signal.aborted) setError(String(reason));
      })
      .finally(() => {
        if (generationAbort.current === abort) {
          generationAbort.current = undefined;
          setStreaming(false);
        }
      });
  };

  return (
    <main className="preview-shell">
      <header className="preview-header">
        <div>
          <p className="eyebrow">Sandboxed adaptive preview</p>
          <h1>{task?.document.title ?? "Task preview"}</h1>
          <p>{status}</p>
        </div>
        <button type="button" onClick={generate} disabled={!task || streaming}>
          {streaming ? "Generating…" : "Generate preview"}
        </button>
      </header>
      {error && <p className="error-panel">{error}</p>}
      <iframe
        className="preview-frame"
        ref={frame}
        src="/renderer.html"
        sandbox="allow-scripts"
        referrerPolicy="no-referrer"
        title="Generated OpenUI preview"
        onLoad={() =>
          frame.current?.contentWindow?.postMessage({ type: "render", response, streaming }, "*")
        }
      />
    </main>
  );
}
