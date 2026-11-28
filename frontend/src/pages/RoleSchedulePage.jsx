import { BriefcaseBusiness, GraduationCap, Search } from "lucide-react";
import { useState } from "react";
import { api } from "../api/client";
import EmptyState from "../components/EmptyState";
import { useApp } from "../state/AppContext";

export default function RoleSchedulePage() {
  const { role, activeVersion } = useApp();
  const [identifier, setIdentifier] = useState(role === "Faculty" ? "1" : "2300030001");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  if (!activeVersion) return <EmptyState title="No active timetable" message="Generate a schedule before opening role-specific views." />;
  const search = async (event) => { event.preventDefault(); setError(""); try { setResult(role === "Faculty" ? await api.facultySchedule(Number(identifier), activeVersion) : await api.studentSchedule(identifier, activeVersion)); } catch (e) { setError(e.message); } };
  return <><section className="page-heading"><div><span className="eyebrow">Personalized access</span><h1>{role} schedule view</h1><p>Students see allocations and personal conflicts. Faculty see only teaching assignments and faculty-specific issues.</p></div></section>{role === "Reviewer" || role === "Admin" ? <div className="notice info-notice">Choose Student or Faculty in the role selector to inspect a personal schedule.</div> : null}<section className="panel role-search"><div className={`title-icon ${role === "Faculty" ? "teal" : "blue"}`}>{role === "Faculty" ? <BriefcaseBusiness /> : <GraduationCap />}</div><form onSubmit={search}><label>{role === "Faculty" ? "Faculty ID" : "Student identifier"}<input value={identifier} onChange={(event) => setIdentifier(event.target.value)} /></label><button className="button primary" type="submit"><Search size={16} />Open schedule</button></form>{error ? <p className="field-error">{error}</p> : null}</section>{result ? <section className="panel"><div className="panel-header"><div><span className="eyebrow">Version {activeVersion}</span><h2>{result.student?.name ?? result.faculty?.name}</h2></div></div><div className="assignment-list">{result.placements.map((item) => <article key={item.class_id}><time>{item.day}<strong>{item.start}</strong></time><div><h3>{item.course_code} · Section {item.section}</h3><p>{item.course_name}</p><span>{item.room}</span></div></article>)}</div></section> : null}</>;
}

