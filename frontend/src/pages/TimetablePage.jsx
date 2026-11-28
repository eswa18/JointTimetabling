import { Filter, RefreshCw } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import EmptyState from "../components/EmptyState";
import TimetableGrid from "../components/TimetableGrid";
import { useApp } from "../state/AppContext";

export default function TimetablePage() {
  const { activeVersion, schedule, loadTimetable, busy } = useApp();
  const [day, setDay] = useState("All days");
  const [course, setCourse] = useState("All courses");
  useEffect(() => { if (activeVersion && !schedule?.placements) loadTimetable().catch(() => {}); }, [activeVersion]);
  const items = schedule?.placements ?? [];
  const filtered = useMemo(() => items.filter((item) => (day === "All days" || item.day === day) && (course === "All courses" || item.course_code === course)), [items, day, course]);
  if (!activeVersion) return <EmptyState title="No schedule generated" message="Create the baseline before opening the weekly timetable." action={<Link className="button primary" to="/generate">Go to generation</Link>} />;
  return <><section className="page-heading"><div><span className="eyebrow">Version {activeVersion}</span><h1>Weekly timetable</h1><p>Filter placements by day or course. On mobile, the grid becomes readable day cards.</p></div><button className="button secondary" onClick={loadTimetable} disabled={busy}><RefreshCw size={16} />Refresh</button></section><section className="panel timetable-panel"><div className="filter-bar"><span><Filter size={16} />Filters</span><label>Day<select value={day} onChange={(event) => setDay(event.target.value)}><option>All days</option>{["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"].map((item) => <option key={item}>{item}</option>)}</select></label><label>Course<select value={course} onChange={(event) => setCourse(event.target.value)}><option>All courses</option>{[...new Set(items.map((item) => item.course_code))].map((item) => <option key={item}>{item}</option>)}</select></label><strong>{filtered.length} placements</strong></div><TimetableGrid items={filtered} /></section></>;
}

