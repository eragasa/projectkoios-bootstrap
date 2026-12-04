import { useEffect, useState, type ElementType } from "react";
import type {
  MarkdownLink,
  TaskBlock,
  TaskDocument,
  TaskProjectSnapshot,
  TaskSnapshot,
} from "@projectkoios/core/control/console/contracts/tasks";
import { getProject, getTask } from "./client.js";

function Links({ links }: { links: MarkdownLink[] }) {
  if (links.length === 0) return null;
  return (
    <span className="source-links">
      {links.map((link, index) => (
        <span key={`${link.target}:${index}`} title={link.target}>
          {link.target}
        </span>
      ))}
    </span>
  );
}

function Block({ block }: { block: TaskBlock }) {
  if (block.type === "heading") {
    const Tag = `h${Math.min(block.depth + 1, 6)}` as ElementType;
    return <Tag>{block.text}</Tag>;
  }
  if (block.type === "paragraph") {
    return (
      <p>
        {block.text}
        <Links links={block.links} />
      </p>
    );
  }
  if (block.type === "code") {
    return (
      <pre>
        <code>{block.value}</code>
      </pre>
    );
  }
  const ListTag = block.ordered ? "ol" : "ul";
  return (
    <ListTag className="task-list">
      {block.items.map((item, index) => (
        <li key={`${index}:${item.text}`} className={item.checked === true ? "checked" : undefined}>
          {item.checked !== null && (
            <span className="checkbox" aria-label={item.checked ? "complete" : "incomplete"}>
              {item.checked ? "✓" : "○"}
            </span>
          )}
          {item.text}
          <Links links={item.links} />
        </li>
      ))}
    </ListTag>
  );
}

function Document({ document }: { document: TaskDocument }) {
  return (
    <article className="document">
      <p className="source-path">{document.sourcePath}</p>
      {document.blocks.map((block, index) => (
        <Block block={block} key={`${block.type}:${index}`} />
      ))}
    </article>
  );
}

export function App() {
  const [project, setProject] = useState<TaskProjectSnapshot>();
  const [task, setTask] = useState<TaskSnapshot>();
  const [selectedSlug, setSelectedSlug] = useState<string>();
  const [error, setError] = useState<string>();

  useEffect(() => {
    const abort = new AbortController();
    void getProject(abort.signal)
      .then(snapshot => {
        setProject(snapshot);
        setSelectedSlug(snapshot.tasks[0]?.slug);
      })
      .catch(reason => {
        if (!abort.signal.aborted) setError(String(reason));
      });
    return () => abort.abort();
  }, []);

  useEffect(() => {
    if (!selectedSlug) return;
    const abort = new AbortController();
    setTask(undefined);
    setError(undefined);
    void getTask(selectedSlug, abort.signal)
      .then(setTask)
      .catch(reason => {
        if (!abort.signal.aborted) setError(String(reason));
      });
    return () => abort.abort();
  }, [selectedSlug]);

  if (error) return <main className="error-panel">Unable to load tasks: {error}</main>;
  if (!project) return <main className="loading">Loading authoritative task documents…</main>;

  return (
    <main className="app-shell">
      <aside className="project-nav">
        <p className="eyebrow">Project Koios bootstrap</p>
        <h1>{project.document.title}</h1>
        {Array.from(new Set(project.tasks.map(item => item.group))).map(group => (
          <section key={group}>
            <h2>{group}</h2>
            {project.tasks
              .filter(item => item.group === group)
              .map(item => (
                <button
                  className={item.slug === selectedSlug ? "selected" : undefined}
                  key={item.slug}
                  onClick={() => setSelectedSlug(item.slug)}
                  type="button"
                >
                  <span>{item.title}</span>
                  <small>{item.checked === true ? "complete" : item.checked === false ? "open" : "tracked"}</small>
                </button>
              ))}
          </section>
        ))}
      </aside>
      <section className="workspace">
        <header className="workspace-header">
          <div>
            <p className="eyebrow">Authoritative Markdown view</p>
            <h2>{task?.document.title ?? "Loading task…"}</h2>
          </div>
          {task && (
            <a
              className="preview-link"
              href={`/preview.html?task=${encodeURIComponent(task.slug)}`}
              target="_blank"
              rel="noreferrer"
            >
              Open adaptive preview
            </a>
          )}
        </header>
        {task && (
          <>
            <Document document={task.document} />
            {task.supportingDocuments.map(document => (
              <Document document={document} key={document.sourcePath} />
            ))}
          </>
        )}
      </section>
    </main>
  );
}
