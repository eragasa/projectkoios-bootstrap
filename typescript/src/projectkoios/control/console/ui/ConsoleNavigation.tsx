export type ConsoleViewId =
  | "overview"
  | "tasks"
  | "dependencies"
  | "collaborators"
  | "active"
  | "session"
  | "reviews"
  | "risks";

export const CONSOLE_VIEWS: Array<{
  id: ConsoleViewId;
  label: string;
  mark: string;
}> = [
  { id: "overview", label: "Overview", mark: "◫" },
  { id: "tasks", label: "All tasks", mark: "☷" },
  { id: "dependencies", label: "Dependencies", mark: "⌘" },
  { id: "collaborators", label: "Collaborators", mark: "◎" },
  { id: "active", label: "Active work", mark: "◉" },
  { id: "session", label: "Pi session", mark: "π" },
  { id: "reviews", label: "Reviews & handoffs", mark: "◇" },
  { id: "risks", label: "Coordination risks", mark: "△" },
];

export function ConsoleNavigation({
  collapsed,
  onCollapsedChange,
  onViewChange,
  riskCount,
  view,
  workspaceLabel,
}: {
  collapsed: boolean;
  onCollapsedChange: (collapsed: boolean) => void;
  onViewChange: (view: ConsoleViewId) => void;
  riskCount: number;
  view: ConsoleViewId;
  workspaceLabel: string;
}) {
  return <aside className="console-nav"><div className="brand"><span className="brand-mark">K</span><div><strong>Project Koios</strong><small>Pi control console</small></div><button aria-label={`${collapsed ? "Expand" : "Collapse"} navigation`} className="navigation-collapse" type="button" onClick={() => onCollapsedChange(!collapsed)}>{collapsed ? "»" : "«"}</button></div><nav aria-label="Console views">{CONSOLE_VIEWS.map(item => <button aria-label={item.label} className={item.id === view ? "selected" : ""} key={item.id} title={item.label} type="button" onClick={() => onViewChange(item.id)}><span>{item.mark}</span><span className="nav-label">{item.label}</span>{item.id === "risks" && riskCount > 0 && <b>{riskCount}</b>}</button>)}</nav><div className="nav-footer"><span className="live-dot" /><div><strong>{workspaceLabel}</strong><small>JSON-authoritative tasks</small></div></div></aside>;
}
