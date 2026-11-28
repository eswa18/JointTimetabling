import { BarChart3, CalendarDays, Database, GitBranch, LayoutDashboard, Menu, RefreshCw, ShieldAlert, Sparkles, Users, Wrench, X } from "lucide-react";
import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { useApp } from "../state/AppContext";

const navigation = [
  ["Dashboard", "/", LayoutDashboard], ["Data", "/data", Database], ["Generate", "/generate", Sparkles],
  ["Timetable", "/timetable", CalendarDays], ["Conflicts", "/conflicts", ShieldAlert], ["What-if Repair", "/repair", Wrench],
  ["Versions", "/versions", GitBranch], ["Evaluation", "/evaluation", BarChart3], ["Role Schedule", "/role-schedule", Users],
];

export default function AppShell() {
  const [open, setOpen] = useState(false);
  const { role, setRole, connection, notice, lastError, activeDataset, activeVersion } = useApp();
  return (
    <div className="app-shell">
      <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
        <div className="brand-row">
          <div className="brand-mark">XT</div>
          <div><strong>Explainable Timetabling</strong><span>KL University Prototype</span></div>
          <button className="icon-button sidebar-close" onClick={() => setOpen(false)} aria-label="Close navigation"><X /></button>
        </div>
        <nav aria-label="Project navigation">
          {navigation.map(([label, path, Icon]) => <NavLink key={path} to={path} end={path === "/"} onClick={() => setOpen(false)}><Icon size={18} /><span>{label}</span></NavLink>)}
        </nav>
        <div className="sidebar-foot">
          <div className="mini-label">Active workspace</div>
          <strong>{activeDataset ? "KL Demo Dataset" : "No dataset"}</strong>
          <span>{activeVersion ? `Version ${activeVersion}` : "Generation pending"}</span>
        </div>
      </aside>
      {open ? <button className="sidebar-scrim" aria-label="Close navigation" onClick={() => setOpen(false)} /> : null}
      <div className="main-column">
        <header className="topbar">
          <button className="icon-button menu-button" onClick={() => setOpen(true)} aria-label="Open navigation"><Menu /></button>
          <div className="breadcrumb"><span>Operations console</span><strong>{role} view</strong></div>
          <div className="topbar-actions">
            <span className={`connection connection-${connection}`}><i />{connection === "connected" ? "System connected" : connection === "checking" ? "Checking system" : "API offline"}</span>
            <label className="role-select">View as role<select aria-label="View as role" value={role} onChange={(event) => setRole(event.target.value)}><option>Admin</option><option>Student</option><option>Faculty</option><option>Reviewer</option></select></label>
          </div>
        </header>
        <main className="content">
          {notice ? <div className="notice success-notice"><RefreshCw size={16} />{notice}</div> : null}
          {lastError ? <div className="notice error-notice"><ShieldAlert size={16} />{lastError}</div> : null}
          <Outlet />
        </main>
      </div>
    </div>
  );
}
