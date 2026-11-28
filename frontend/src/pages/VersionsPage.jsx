import { GitBranch, RotateCcw } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "../api/client";
import EmptyState from "../components/EmptyState";
import StatusBadge from "../components/StatusBadge";
import { useApp } from "../state/AppContext";

export default function VersionsPage() {
  const { activeVersion, setActiveVersion, setSchedule, setNotice } = useApp();
  const [versions, setVersions] = useState([]);
  const [compare, setCompare] = useState(null);
  const load = () => api.versions().then((result) => setVersions(result.items)).catch(() => setVersions([]));
  useEffect(load, [activeVersion]);
  const restore = async (id) => { if (!window.confirm(`Restore version ${id} as a new accepted version?`)) return; const result = await api.restore(id); const restoredSchedule = await api.schedule(result.version_id); setActiveVersion(result.version_id); setSchedule(restoredSchedule); setNotice(`Version ${id} restored as version ${result.version_id}`); };
  const compareLatest = async () => { if (versions.length < 2) return; setCompare(await api.compare(versions[1].id, versions[0].id)); };
  if (!versions.length) return <EmptyState title="No version history" message="Generate a timetable to create the first immutable schedule version." />;
  return <><section className="page-heading"><div><span className="eyebrow">Audit & lineage</span><h1>Schedule versions</h1><p>Applied repairs and restores create children. Historical versions are never overwritten.</p></div><button className="button secondary" onClick={compareLatest} disabled={versions.length < 2}>Compare latest</button></section><section className="panel table-panel"><div className="table-wrap"><table><thead><tr><th>Version</th><th>Parent</th><th>Status</th><th>Seed</th><th>Hard</th><th>Cost</th><th>Conflicts</th><th>Created</th><th /></tr></thead><tbody>{versions.map((item) => <tr key={item.id} className={item.id === activeVersion ? "active-row" : ""}><td><strong>v{item.id}</strong>{item.id === activeVersion ? <small>Active</small> : null}</td><td>{item.parent_version_id ? `v${item.parent_version_id}` : "Baseline"}</td><td><StatusBadge tone="success">{item.status}</StatusBadge></td><td>{item.seed}</td><td>{item.metrics.hard_violations}</td><td>{item.metrics.weighted_cost}</td><td>{item.metrics.student_conflicts}</td><td>{new Date(item.created_at).toLocaleString()}</td><td><button className="icon-button" aria-label={`Restore version ${item.id}`} onClick={() => restore(item.id)}><RotateCcw size={16} /></button></td></tr>)}</tbody></table></div></section>{compare ? <section className="panel compare-summary"><GitBranch /><div><h2>v{compare.left} → v{compare.right}</h2><p>Student conflicts {compare.kpi_delta.student_conflicts > 0 ? "+" : ""}{compare.kpi_delta.student_conflicts}; weighted cost {compare.kpi_delta.weighted_cost > 0 ? "+" : ""}{compare.kpi_delta.weighted_cost}; room utilization {compare.kpi_delta.room_utilization > 0 ? "+" : ""}{compare.kpi_delta.room_utilization}%.</p></div></section> : null}</>;
}
