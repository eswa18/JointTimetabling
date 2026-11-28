import { ArrowRight, BookOpen, Building2, CalendarCheck2, Clock3, ShieldCheck, Users } from "lucide-react";
import { Link } from "react-router-dom";
import MetricCard from "../components/MetricCard";
import StatusBadge from "../components/StatusBadge";
import { useApp } from "../state/AppContext";

export default function DashboardPage() {
  const { activeDataset, activeVersion, schedule } = useApp();
  const metrics = schedule?.metrics;
  return <>
    <section className="page-heading dashboard-heading">
      <div><span className="eyebrow">KLCAP-2026-00046</span><h1>Scheduling control room</h1><p>Build a feasible timetable, allocate students, inspect decisions, and repair conflicts with a complete audit trail.</p></div>
      <div className="heading-actions"><StatusBadge tone={metrics?.hard_violations === 0 ? "success" : "neutral"}><ShieldCheck size={14} />{metrics ? `${metrics.hard_violations} hard violations` : "Ready for data"}</StatusBadge><Link className="button primary" to={activeDataset ? "/generate" : "/data"}>{activeDataset ? "Generate schedule" : "Load dataset"}<ArrowRight size={17} /></Link></div>
    </section>
    <section className="metrics-grid" aria-label="Schedule metrics">
      <MetricCard icon={CalendarCheck2} label="Active version" value={activeVersion ? `v${activeVersion}` : "—"} helper={activeVersion ? "Accepted schedule" : "Not generated"} />
      <MetricCard icon={ShieldCheck} label="Hard violations" value={metrics?.hard_violations ?? "—"} helper={metrics ? "Feasibility gate" : "Awaiting generation"} tone="green" />
      <MetricCard icon={Users} label="Student conflicts" value={metrics?.student_conflicts ?? "—"} helper={metrics ? "Needs review" : "Awaiting allocation"} tone="amber" />
      <MetricCard icon={Building2} label="Room utilization" value={metrics ? `${metrics.room_utilization}%` : "—"} helper="Occupied seat-time" tone="teal" />
    </section>
    <div className="dashboard-grid">
      <section className="panel workflow-panel"><div className="panel-header"><div><span className="eyebrow">Connected workflow</span><h2>From data to defended decision</h2></div><Clock3 size={21} /></div><div className="workflow-list">
        {[
          ["01", "Validate data", activeDataset ? "Complete" : "Next", "Load the sample or import ITC 2019 XML."],
          ["02", "Generate & section", activeVersion ? "Complete" : activeDataset ? "Ready" : "Locked", "Hard constraints first, then weighted quality."],
          ["03", "Explain conflicts", activeVersion ? "Ready" : "Locked", "Show the rule, impact, and alternatives."],
          ["04", "Repair & version", activeVersion ? "Ready" : "Locked", "Preview changes before creating a new version."],
        ].map(([step, title, status, text]) => <div className="workflow-item" key={step}><span className="step-number">{step}</span><div><strong>{title}</strong><p>{text}</p></div><StatusBadge tone={status === "Complete" ? "success" : status === "Ready" || status === "Next" ? "info" : "neutral"}>{status}</StatusBadge></div>)}
      </div></section>
      <section className="panel dataset-panel"><div className="panel-header"><div><span className="eyebrow">Dataset</span><h2>{activeDataset?.name ?? "No active dataset"}</h2></div><BookOpen size={21} /></div>{activeDataset ? <><div className="dataset-stat-grid"><div><strong>{activeDataset.counts.courses}</strong><span>Courses</span></div><div><strong>{activeDataset.counts.classes}</strong><span>Classes</span></div><div><strong>{activeDataset.counts.students}</strong><span>Students</span></div><div><strong>{activeDataset.counts.rooms}</strong><span>Rooms</span></div></div><div className="dataset-check"><ShieldCheck size={18} /><div><strong>Validated source</strong><span>Checksum {activeDataset.checksum.slice(0, 12)}…</span></div></div></> : <div className="compact-empty"><p>Load the realistic university fixture to start the complete demo flow.</p><Link to="/data" className="text-link">Open data workspace <ArrowRight size={15} /></Link></div>}</section>
    </div>
  </>;
}

