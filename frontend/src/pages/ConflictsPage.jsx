import { ShieldCheck } from "lucide-react";
import { useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import ConflictCard from "../components/ConflictCard";
import EmptyState from "../components/EmptyState";
import { useApp } from "../state/AppContext";

export default function ConflictsPage() {
  const { activeVersion, conflicts, loadConflicts, setSelectedConflict, busy } = useApp();
  const navigate = useNavigate();
  useEffect(() => { if (activeVersion) loadConflicts().catch(() => {}); }, [activeVersion]);
  if (!activeVersion) return <EmptyState title="No version to inspect" message="Generate a timetable before diagnosing conflicts." action={<Link className="button primary" to="/generate">Generate timetable</Link>} />;
  const review = (conflict) => { setSelectedConflict(conflict); navigate("/repair"); };
  return <><section className="page-heading"><div><span className="eyebrow">Diagnosis</span><h1>Explained conflicts</h1><p>Every issue names the rule, measured impact, selection reason, and possible actions.</p></div><button className="button secondary" onClick={loadConflicts} disabled={busy}>Run analysis</button></section>{conflicts.length ? <div className="conflict-list">{conflicts.map((item) => <ConflictCard key={item.id} conflict={item} onReview={review} />)}</div> : <section className="panel success-empty"><ShieldCheck size={36} /><h2>No unresolved conflicts</h2><p>This version has cleared the review queue.</p></section>}</>;
}

