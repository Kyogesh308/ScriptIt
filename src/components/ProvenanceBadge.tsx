import { AlertTriangle, CheckCircle2, Info, Sparkles, XCircle } from "lucide-react";
import { ProvenanceStatus } from "../model/schema";

export function ProvenanceBadge({
  status,
  label,
}: {
  status: ProvenanceStatus;
  label?: string;
}) {
  if (status === "entered") return null;

  const map: Record<
    Exclude<ProvenanceStatus, "entered">,
    { cls: string; text: string; icon: JSX.Element }
  > = {
    derived: {
      cls: "badge badge-info",
      text: label ?? "Derived",
      icon: <Info size={11} aria-hidden="true" />,
    },
    default: {
      cls: "badge badge-warning",
      text: label ?? "Default",
      icon: <Sparkles size={11} aria-hidden="true" />,
    },
    missing: {
      cls: "badge badge-error",
      text: label ?? "Unresolved",
      icon: <XCircle size={11} aria-hidden="true" />,
    },
    approved: {
      cls: "badge badge-accent",
      text: label ?? "Approved",
      icon: <CheckCircle2 size={11} aria-hidden="true" />,
    },
    stale: {
      cls: "badge badge-warning",
      text: label ?? "Stale",
      icon: <AlertTriangle size={11} aria-hidden="true" />,
    },
  };

  const item = map[status];
  return (
    <span className={item.cls} title={`Status: ${item.text}`}>
      {item.icon}
      <span>{item.text}</span>
    </span>
  );
}
