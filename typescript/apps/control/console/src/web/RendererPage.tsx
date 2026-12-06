import { Renderer, type OpenUIError } from "@openuidev/react-lang";
import React, { useEffect, useState } from "react";
import { controlConsoleLibrary } from "@projectkoios/core/control/console/openui/library";

interface RenderMessage {
  type: "render";
  response: string;
  streaming: boolean;
}

function isRenderMessage(value: unknown): value is RenderMessage {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Partial<RenderMessage>;
  return (
    candidate.type === "render" &&
    typeof candidate.response === "string" &&
    typeof candidate.streaming === "boolean"
  );
}

export function RendererPage() {
  const [message, setMessage] = useState<RenderMessage>({
    type: "render",
    response: "",
    streaming: false,
  });
  const [errors, setErrors] = useState<OpenUIError[]>([]);

  useEffect(() => {
    const receive = (event: MessageEvent<unknown>): void => {
      if (event.source === window.parent && isRenderMessage(event.data)) {
        setMessage(event.data);
      }
    };
    window.addEventListener("message", receive);
    window.parent.postMessage({ type: "renderer-ready" }, "*");
    return () => window.removeEventListener("message", receive);
  }, []);

  if (!message.response) {
    return <main className="renderer-empty">Generate a preview to render the task dashboard.</main>;
  }

  return (
    <main className="renderer-shell">
      {errors.length > 0 && !message.streaming && (
        <p className="error-panel">The generated response was not valid for the read-only UI library.</p>
      )}
      <Renderer
        response={message.response}
        library={controlConsoleLibrary}
        isStreaming={message.streaming}
        toolProvider={null}
        onError={setErrors}
        publishObservability={false}
      />
    </main>
  );
}
