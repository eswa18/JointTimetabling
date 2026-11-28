import { CircleDashed } from "lucide-react";

export default function EmptyState({ title, message, action }) {
  return <div className="empty-state"><CircleDashed size={28} /><h3>{title}</h3><p>{message}</p>{action}</div>;
}

