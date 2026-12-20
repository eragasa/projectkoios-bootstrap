import type { ReactNode } from "react";

export function Badge({ value }: { value: string }) {
  return <span className={`status-badge status-${value.toLowerCase().replaceAll(" ", "-")}`}>{value}</span>;
}

export function Metric({
  label,
  value,
  note,
}: {
  label: string;
  value: string | number;
  note: string;
}) {
  return <article className="metric-card"><p>{label}</p><strong>{value}</strong><span>{note}</span></article>;
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="empty-state">{children}</p>;
}
