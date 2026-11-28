import { ArrowRight, TriangleAlert, Users } from "lucide-react";
import StatusBadge from "./StatusBadge";

export default function ConflictCard({ conflict, onReview }) {
  return <article className="conflict-card"><div className="conflict-icon"><TriangleAlert /></div><div className="conflict-body"><div className="conflict-title"><div><span className="eyebrow">{conflict.code.replaceAll("_", " ")}</span><h3>{conflict.title}</h3></div><StatusBadge tone="warning">{conflict.severity}</StatusBadge></div><p>{conflict.summary}</p><div className="conflict-meta"><span><Users size={15} />{conflict.affected_count} affected</span><span>{conflict.alternatives_checked} alternatives checked</span></div><button className="button secondary" onClick={() => onReview(conflict)} aria-label={`Review conflict ${conflict.course_code}`}>Review conflict <ArrowRight size={16} /></button></div></article>;
}

