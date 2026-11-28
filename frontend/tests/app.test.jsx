import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import App from "../src/App";


const dataset = {
  id: 1,
  name: "KL University Demonstration Dataset",
  checksum: "abc123",
  counts: { courses: 6, classes: 12, rooms: 4, faculty: 5, students: 24, requests: 96 },
};

const placements = [
  { class_id: 1, course_code: "CS301", course_name: "Design and Analysis of Algorithms", section: "A", room: "C-201", room_id: 1, timeslot_id: 1, day: "Monday", start: "09:00", end: "10:00", faculty: "Dr. Anitha Rao", faculty_id: 1 },
  { class_id: 2, course_code: "MA204", course_name: "Discrete Mathematics", section: "A", room: "C-202", room_id: 2, timeslot_id: 5, day: "Tuesday", start: "11:00", end: "12:00", faculty: "Dr. Kiran Kumar", faculty_id: 2 },
];

const generated = {
  version_id: 1,
  status: "feasible",
  seed: 42,
  metrics: { feasible: true, hard_violations: 0, weighted_cost: 18, student_conflicts: 1, room_utilization: 78.4, repair_latency_ms: 0, fairness: { by_cohort: { "CSE-4": 1 } } },
  placements,
  unplaced: [],
};

const conflict = {
  id: "v1-conflict-1",
  code: "STUDENT_COLLISION",
  course_code: "CS301",
  title: "Student timetable overlap",
  summary: "18 students have CS301-A and MA204-A on Monday at 10:00.",
  rule: "A student cannot attend two allocated classes at the same time.",
  severity: "warning",
  affected_count: 18,
  decision_reason: "The baseline selected the lowest-cost feasible placement.",
  alternatives_checked: 6,
  possible_actions: ["Move the class to another valid timeslot"],
};

function json(payload, status = 200) {
  return Promise.resolve({ ok: status >= 200 && status < 300, status, json: () => Promise.resolve(payload) });
}

beforeEach(() => {
  vi.stubGlobal("fetch", vi.fn((url, options = {}) => {
    const path = String(url);
    if (path.endsWith("/api/health")) return json({ status: "ok", database: "connected" });
    if (path.endsWith("/api/datasets/sample/load")) return json(dataset, 201);
    if (path.endsWith("/api/schedules/generate")) return json(generated, 201);
    if (path.endsWith("/api/schedules/1/timetable")) return json({ version_id: 1, items: placements });
    if (path.endsWith("/api/schedules/1/conflicts")) return json({ version_id: 1, items: [conflict], total: 1 });
    if (path.endsWith("/api/schedules/1/what-if")) return json({ can_apply: false, hard_violations: [{ code: "NO_CHANGE", explanation: "The proposed placement is identical." }], kpi_delta: { weighted_cost: 0, student_conflicts: 0, room_utilization: 0 } });
    if (path.endsWith("/api/schedules/1/repairs")) return json({ items: [{ id: "v1-conflict-1-repair-1", rank: 1, change: "Move CS301-A to Tuesday 11:00", can_apply: true, affected_users: 18, latency_ms: 8.2, before: { hard_violations: 0, weighted_cost: 18, student_conflicts: 1, room_utilization: 78.4 }, after: { hard_violations: 0, weighted_cost: 20, student_conflicts: 0, room_utilization: 78.4 }, explanation: "Removes the overlap while preserving hard constraints." }] });
    if (path.includes("/repairs/") && path.endsWith("/apply")) return json({ version_id: 2, parent_version_id: 1, hard_violations: 0, metrics: { ...generated.metrics, student_conflicts: 0, weighted_cost: 20, repair_latency_ms: 8.2 } }, 201);
    if (path.endsWith("/api/versions")) return json({ total: 1, items: [{ id: 1, parent_version_id: null, status: "accepted", seed: 42, created_at: "2026-09-22T10:00:00", metrics: generated.metrics }] });
    if (path.endsWith("/api/review/1")) return json({ version_id: 1, status: "accepted", metrics: generated.metrics, fairness: generated.metrics.fairness, conflicts: [conflict] });
    if (path.endsWith("/api/versions/1/restore")) return json({ version_id: 2, parent_version_id: 1, status: "accepted", metrics: generated.metrics }, 201);
    if (path.endsWith("/api/schedules/2")) return json({ ...generated, version_id: 2, parent_version_id: 1 });
    if (path.endsWith("/api/faculty/1/schedule?version=1")) return json({ faculty: { id: 1, name: "Dr. Anitha Rao" }, placements: [placements[0]], conflicts: [] });
    return json({ error: { code: "NOT_FOUND", message: "Unknown test URL" } }, 404);
  }));
});

describe("connected prototype", () => {
  it("shows project navigation, role selector, and API state", async () => {
    render(<App />);
    expect(screen.getByText("Explainable Timetabling")).toBeInTheDocument();
    expect(screen.getByLabelText("View as role")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Conflicts/ })).toBeInTheDocument();
    expect(await screen.findByText("System connected")).toBeInTheDocument();
  });

  it("loads sample data and generates a schedule", async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole("link", { name: /Data/ }));
    await user.click(screen.getByRole("button", { name: "Load sample dataset" }));
    expect(await screen.findByText("24 students")).toBeInTheDocument();
    await user.click(screen.getByRole("link", { name: /Generate/ }));
    await user.click(screen.getByRole("button", { name: "Generate timetable" }));
    expect(await screen.findByText("Schedule generated")).toBeInTheDocument();
  });

  it("previews a repair before applying it", async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole("link", { name: /Data/ }));
    await user.click(screen.getByRole("button", { name: "Load sample dataset" }));
    await user.click(screen.getByRole("link", { name: /Generate/ }));
    await user.click(screen.getByRole("button", { name: "Generate timetable" }));
    await user.click(screen.getByRole("link", { name: /Conflicts/ }));
    await user.click(await screen.findByRole("button", { name: "Review conflict CS301" }));
    await user.click(screen.getByRole("button", { name: "Preview manual edit" }));
    expect(await screen.findByText("Manual edit rejected")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Find repair options" }));
    expect(await screen.findByText("Before and after impact")).toBeInTheDocument();
    const apply = screen.getByRole("button", { name: "Apply validated repair" });
    expect(apply).toBeEnabled();
    await user.click(apply);
    expect(await screen.findByText("Validated repair applied as version 2")).toBeInTheDocument();
  });

  it("switches to a faculty-specific schedule", async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.click(screen.getByRole("link", { name: /Data/ }));
    await user.click(screen.getByRole("button", { name: "Load sample dataset" }));
    await user.click(screen.getByRole("link", { name: /Generate/ }));
    await user.click(screen.getByRole("button", { name: "Generate timetable" }));
    await user.selectOptions(screen.getByLabelText("View as role"), "Faculty");
    await user.click(screen.getByRole("link", { name: /Role Schedule/ }));
    await user.click(screen.getByRole("button", { name: "Open schedule" }));
    expect(await screen.findByRole("heading", { name: "Dr. Anitha Rao" })).toBeInTheDocument();
  });
});
