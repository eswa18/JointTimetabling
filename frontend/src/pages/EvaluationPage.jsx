import { BarChart3, ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import EmptyState from "../components/EmptyState";
import MetricCard from "../components/MetricCard";
import { useApp } from "../state/AppContext";

export default function EvaluationPage() {
  const { activeVersion } = useApp();
  const [review, setReview] = useState(null);
  useEffect(() => { if (activeVersion) api.review(activeVersion).then(setReview); }, [activeVersion]);
  if (!activeVersion) return <EmptyState title="No evaluation available" message="Generate a schedule to calculate quality and fairness indicators." action={<Link className="button primary" to="/generate">Generate timetable</Link>} />;
  if (!review) return <div className="loading-panel">Calculating evaluation…</div>;
  const metrics = review.metrics;
  return <><section className="page-heading"><div><span className="eyebrow">Independent review · Version {activeVersion}</span><h1>Quality & fairness evaluation</h1><p>Aggregate improvements are shown beside cohort and course breakdowns so harmed groups are not hidden.</p></div></section><section className="metrics-grid"><MetricCard icon={ShieldCheck} label="Feasibility" value={metrics.feasible ? "Passed" : "Failed"} helper={`${metrics.hard_violations} hard violations`} tone="green" /><MetricCard icon={BarChart3} label="Weighted cost" value={metrics.weighted_cost} helper="Lower is better" /><MetricCard label="Student conflicts" value={metrics.student_conflicts} helper="Allocated overlaps" tone="amber" /><MetricCard label="Room utilization" value={`${metrics.room_utilization}%`} helper="Seat-time utilization" tone="teal" /></section><div className="two-column"><section className="panel"><div className="panel-header"><div><span className="eyebrow">Fairness lens</span><h2>Conflicts by cohort</h2></div></div><div className="bar-list">{Object.entries(review.fairness?.by_cohort ?? {}).map(([key, value]) => <div key={key}><span>{key}</span><div><i style={{ width: `${Math.max(8, value * 45)}%` }} /></div><strong>{value}</strong></div>)}</div></section><section className="panel"><div className="panel-header"><div><span className="eyebrow">Evidence</span><h2>Acceptance snapshot</h2></div></div><dl className="snapshot-list"><div><dt>Schedule status</dt><dd>{review.status}</dd></div><div><dt>Repair latency</dt><dd>{metrics.repair_latency_ms} ms</dd></div><div><dt>Rejected edits</dt><dd>{metrics.manual_edit_rejection_rate}%</dd></div><div><dt>Open explanations</dt><dd>{review.conflicts.length}</dd></div></dl></section></div></>;
}

