import { CONSOLE_VIEWS, type ConsoleViewId } from "./ConsoleNavigation.js";

export function ConsoleHeader({
  branch,
  head,
  inspectorOpen,
  onOpenInspector,
  view,
}: {
  branch: string;
  head: string;
  inspectorOpen: boolean;
  onOpenInspector: () => void;
  view: ConsoleViewId;
}) {
  const viewLabel = CONSOLE_VIEWS.find(item => item.id === view)?.label ?? view;
  return <header className="console-header"><div><p className="eyebrow">{viewLabel}</p><h1>{view === "overview" ? "Coordination at a glance" : viewLabel}</h1><p>Authoritative structured documents and bounded live evidence remain separate.</p></div><div className="console-header-actions">{view !== "session" && <button aria-controls="task-inspector" aria-expanded={inspectorOpen} className="inspector-toggle" type="button" onClick={onOpenInspector}>Task details</button>}<div className="header-evidence"><span>{branch}</span><code>{head}</code></div></div></header>;
}
