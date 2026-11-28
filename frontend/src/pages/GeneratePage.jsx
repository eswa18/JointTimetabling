import { Settings2, Sparkles } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import EmptyState from "../components/EmptyState";
import MetricCard from "../components/MetricCard";
import StatusBadge from "../components/StatusBadge";
import { useApp } from "../state/AppContext";

export default function GeneratePage() {
  const { activeDataset, schedule, generate, busy } = useApp();
  const [seed, setSeed] = useState(42);
  const [weights, setWeights] = useState({ student_preference: 4, faculty_preference: 3, compactness: 2, room_fit: 1, late_classes: 2 });
  if (!activeDataset) return <EmptyState title="Load a dataset first" message="Generation needs validated course, room, faculty, and student records." action={<Link className="button primary" to="/data">Open data workspace</Link>} />;
  const submit = (event) => { event.preventDefault(); generate({ seed: Number(seed), weights }); };
  return <>
    <section className="page-heading"><div><span className="eyebrow">Construction engine</span><h1>Generate a baseline timetable</h1><p>Hard constraints are enforced before weighted preferences are scored. The same seed reproduces the same result.</p></div><StatusBadge tone="info"><Settings2 size={14} />Deterministic mode</StatusBadge></section>
    <div className="generate-layout"><form className="panel generator-form" onSubmit={submit}><div className="panel-header"><div><h2>Run configuration</h2><p>Keep seed 42 for the standard demonstration.</p></div><Sparkles /></div><label>Reproducibility seed<input type="number" value={seed} onChange={(event) => setSeed(event.target.value)} /></label><h3>Soft-constraint weights</h3><div className="weight-grid">{Object.entries(weights).map(([key, value]) => <label key={key}>{key.replaceAll("_", " ")}<input type="number" min="0" max="10" value={value} onChange={(event) => setWeights((current) => ({ ...current, [key]: Number(event.target.value) }))} /></label>)}</div><div className="hard-gate"><strong>Safety gate</strong><p>A version cannot be accepted while any hard violation remains.</p></div><button className="button primary wide" type="submit" disabled={busy}>{busy ? "Generating…" : "Generate timetable"}</button></form>
      <section className="panel generation-result">{schedule ? <><div className="result-banner"><div className="result-check">✓</div><div><span className="eyebrow">Generation complete</span><h2>Feasible timetable ready</h2><p>Version {schedule.version_id} · seed {schedule.seed}</p></div></div><div className="mini-metrics"><MetricCard label="Hard violations" value={schedule.metrics.hard_violations} tone="green" /><MetricCard label="Weighted cost" value={schedule.metrics.weighted_cost} /><MetricCard label="Room use" value={`${schedule.metrics.room_utilization}%`} tone="teal" /></div>{schedule.unplaced?.length ? <div className="warning-box"><strong>{schedule.unplaced.length} class(es) unplaced</strong><p>{schedule.unplaced[0].explanation}</p></div> : <div className="success-box">All classes received a hard-feasible placement.</div>}<Link className="button secondary wide" to="/timetable">Open weekly timetable</Link></> : <div className="compact-empty centered"><Sparkles size={32} /><h2>Ready to generate</h2><p>The result will show feasibility, cost, utilization, and any unplaced classes.</p></div>}</section>
    </div>
  </>;
}
