# Connected Timetabling Prototype Design

## 1. Purpose

Build a connected prototype for **KLCAP-2026-00046 - Joint Course Timetabling and Student Sectioning with Explainable Conflict Repair**. The prototype must demonstrate an end-to-end workflow instead of an isolated dashboard: load data, validate it, generate a timetable, allocate students to sections, diagnose conflicts, test manual changes, repair conflicts, and retain versioned results.

The primary audience is the KL University capstone review panel. Secondary users are timetable administrators, students, faculty, and independent reviewers.

## 2. Approved Technology and Constraints

- Frontend: React, Vite, JavaScript, and plain CSS. Tailwind is not used.
- Backend: Python FastAPI.
- Database: SQLite for the prototype.
- Optimization approach: deterministic greedy construction followed by conflict-aware local repair.
- Input: a bundled realistic sample dataset and ITC 2019 XML upload.
- Deployment: one connected web application with the frontend calling the FastAPI service.
- Reproducibility: the same dataset, configuration, and seed must reproduce the same schedule.

## 3. Scope

### Included

- Four role views: Admin, Student, Faculty, and Reviewer.
- Dataset overview and ITC XML upload.
- XML schema and domain validation with actionable errors.
- Course, class, room, faculty, section, and student-request records.
- Configurable hard and soft constraints.
- Deterministic initial timetable generation.
- Student-to-section allocation.
- Weekly timetable display with filters.
- Conflict detection and plain-language explanations.
- What-if edits for time, room, faculty, and section changes.
- Validation before every manual change is committed.
- Conflict repair suggestions with before/after comparison.
- Fairness and quality indicators.
- Version history, comparison, and restore.
- KPI summary for feasibility, weighted cost, student conflicts, room utilization, repair latency, and rejected edits.

### Deferred beyond the first prototype

- Production authentication and institutional single sign-on.
- PostgreSQL deployment and multi-tenant data isolation.
- Full ITC 2019 solver competitiveness.
- Adaptive large-neighbourhood search training or automatic parameter learning.
- Real notification delivery, external calendar synchronization, and university ERP integration.
- High-availability infrastructure.

The architecture leaves clear extension points for OR-Tools CP-SAT, ALNS, PostgreSQL, and real authentication.

## 4. User Experience

### Shared layout

The application opens directly on a working scheduling dashboard. A left navigation area exposes Dashboard, Data, Generate, Timetable, Conflicts, What-if Repair, Versions, and Evaluation. A demo-role selector switches among Admin, Student, Faculty, and Reviewer views without requiring login.

The visual direction is a dense but readable academic operations console: deep navy navigation, blue and teal data accents, amber warnings, red hard conflicts, green validated states, clear tables, and a weekly timetable grid. The interface must work on desktop and mobile without horizontal clipping.

### Admin

- Review dataset statistics and validation state.
- Load the built-in sample or upload an ITC XML file.
- Configure weights, seed, and repair limits.
- Generate the timetable and section allocations.
- Inspect conflicts, run repairs, and publish a schedule version.

### Student

- View the personal weekly timetable.
- See assigned sections and unresolved conflicts.
- View a plain-language reason for each assignment or conflict.

### Faculty

- View teaching assignments by day and course.
- See room or time conflicts affecting the faculty member.
- Submit a simulated what-if change for validation.

### Reviewer

- Compare baseline and repaired schedules.
- Inspect hard violations, soft-penalty breakdown, fairness indicators, and latency.
- Review version history and evidence for accepted or rejected changes.

## 5. Core Workflow

1. The user selects the built-in dataset or uploads an ITC XML file.
2. The backend parses and validates the dataset.
3. Invalid files are rejected with field, record, and reason details.
4. The user configures a deterministic seed and constraint weights.
5. The scheduler places classes while enforcing hard constraints first.
6. The sectioning service allocates students to compatible sections.
7. The evaluator calculates hard violations, soft penalties, conflicts, utilization, and fairness.
8. The user opens a conflict and sees the violated rule, affected entities, and possible actions.
9. A what-if change is evaluated without modifying the accepted schedule.
10. The repair engine proposes a bounded change and reports its expected KPI impact.
11. An accepted change creates a new immutable schedule version with an audit entry.
12. The reviewer can compare or restore versions.

## 6. Constraint Model

### Hard constraints

- A room cannot host more than one class at the same time.
- A faculty member cannot teach more than one class at the same time.
- A student cannot attend two allocated classes at the same time.
- Room capacity must meet class enrollment.
- A class must use an allowed time and room domain.
- Required class relationships from the imported dataset must be respected.
- A student must be assigned to at most one section for each course component.

Hard constraints are checked before soft-cost optimization. Any flow that attempts to optimize soft penalties while hard violations remain is marked unsafe and cannot produce an accepted version.

### Soft constraints

- Student time preferences.
- Faculty time preferences.
- Compact student schedules.
- Compact faculty schedules.
- Balanced section sizes.
- Room-capacity fit.
- Reduced late-day classes.
- Reduced unnecessary room changes.

Each soft constraint has an editable weight. The evaluation output includes a per-constraint cost breakdown.

## 7. Scheduling and Repair Design

### Baseline scheduler

1. Sort classes by difficulty using number of allowed placements, enrollment, and dependency count.
2. Generate candidate time-room pairs.
3. Remove candidates that violate hard constraints.
4. Score remaining candidates by weighted soft penalties.
5. Select the best candidate using the deterministic seed for stable tie-breaking.
6. Mark any unplaced class with an explanation rather than silently forcing an invalid placement.

### Student sectioning

Students are processed in a deterministic order. Candidate sections are filtered by capacity and timetable compatibility, then scored using preference satisfaction, section balance, and conflict count.

### Repair engine

For a selected conflict, the engine explores a bounded neighbourhood of time, room, and section moves. It returns up to three ranked suggestions. Each suggestion contains:

- the proposed change;
- hard-constraint result;
- soft-cost difference;
- student-conflict difference;
- utilization difference;
- affected students and faculty;
- a plain-language explanation;
- measured repair latency.

No suggestion is applied until the user explicitly accepts it. Acceptance creates a new validated version.

## 8. Data Model

Primary SQLite entities:

- `datasets`: source, filename, checksum, import status, and validation summary.
- `courses`: code, name, department, and credits.
- `classes`: course, component, duration, enrollment, and allowed domains.
- `rooms`: name, capacity, and features.
- `timeslots`: day, start time, end time, and label.
- `faculty`: name and availability or preference information.
- `students`: identifier and display name.
- `student_requests`: student, course, and preference priority.
- `sections`: course, capacity, and assigned faculty.
- `placements`: schedule version, class, room, and timeslot.
- `section_allocations`: schedule version, student, and section.
- `conflicts`: type, severity, affected records, explanation, and status.
- `schedule_versions`: parent version, seed, objective values, status, and creation time.
- `audit_events`: action, role, entity, before state, after state, validation result, and timestamp.

## 9. API Contract

### Dataset APIs

- `GET /api/datasets/sample` - describe the bundled sample.
- `POST /api/datasets/sample/load` - reset and load the sample dataset.
- `POST /api/datasets/import` - upload and validate an ITC XML file.
- `GET /api/datasets/{id}/validation` - return validation results.

### Scheduling APIs

- `POST /api/schedules/generate` - generate a baseline using dataset, weights, and seed.
- `GET /api/schedules/{version_id}` - return timetable, allocations, metrics, and status.
- `GET /api/schedules/{version_id}/timetable` - return filterable timetable data.
- `GET /api/schedules/{version_id}/conflicts` - return explained conflicts.

### Repair and version APIs

- `POST /api/schedules/{version_id}/what-if` - evaluate a proposed edit without committing it.
- `POST /api/schedules/{version_id}/repairs` - generate ranked repair suggestions.
- `POST /api/schedules/{version_id}/repairs/{repair_id}/apply` - validate and create a new version.
- `GET /api/versions` - list versions and metrics.
- `GET /api/versions/compare?left={id}&right={id}` - compare two versions.
- `POST /api/versions/{id}/restore` - create a new version from a previous accepted state.

### Role APIs

- `GET /api/students/{id}/schedule?version={id}`
- `GET /api/faculty/{id}/schedule?version={id}`
- `GET /api/review/{version_id}`

All API failures use a consistent JSON structure with `code`, `message`, and optional `details`.

## 10. Explainability

Every conflict explanation answers:

1. What happened?
2. Which hard or soft rule is involved?
3. Who or what is affected?
4. Why was the current placement chosen?
5. Which alternatives were checked?
6. What change is recommended and what trade-off does it create?

Example: "CS301 Section A overlaps with MA204 for 18 students on Monday at 10:00. Moving CS301 to Tuesday at 11:00 removes all 18 conflicts, keeps room capacity valid, and increases the faculty-preference cost by 2 points."

## 11. Safety, Errors, and Recovery

- Malformed XML is rejected before database changes are committed.
- Imports run transactionally so partial datasets are not retained.
- Generation errors leave the previous accepted schedule untouched.
- Manual changes are evaluated through the what-if endpoint before commit.
- Hard-constraint violations cannot be accepted as a valid version.
- If repair fails, the system retains and identifies the last accepted version.
- Every applied or rejected edit records an audit event.
- The UI clearly distinguishes accepted, draft, invalid, and restored versions.

These behaviours cover the specification's core negative tests: soft-before-hard optimization, ignored section dependencies, unvalidated overrides, evaluation leakage, and unsafe automatic acceptance.

## 12. Metrics and Fairness

The prototype reports:

- feasible-schedule status and hard-violation count;
- weighted objective cost and component breakdown;
- student-conflict count;
- room utilization percentage;
- repair latency in milliseconds;
- manual-edit rejection rate;
- section-size distribution;
- conflict counts by student cohort, course, faculty member, and time band.

The dashboard must show both overall values and group breakdowns so an aggregate improvement cannot hide a harmed subgroup.

## 13. Testing Strategy

- Unit tests for XML parsing, hard constraints, soft scores, section allocation, conflict explanations, and repair ranking.
- API tests for sample loading, file rejection, schedule generation, what-if validation, repair application, comparison, and restore.
- Determinism test confirming identical results for the same seed and configuration.
- Negative tests for each safety condition in the source specification.
- Frontend tests for the principal data, timetable, conflict, repair, and version flows.
- End-to-end smoke test covering sample load through accepted repair.

## 14. Prototype Acceptance Criteria

The prototype is accepted when it can:

1. Load the bundled sample and import a valid ITC-style XML file.
2. Reject an invalid file with useful validation messages.
3. Generate a deterministic timetable with zero hard violations for the bundled sample.
4. Allocate students to sections and report unresolved conflicts.
5. Display role-specific schedules.
6. Explain a conflict in plain language.
7. Evaluate a what-if edit without corrupting the accepted version.
8. Produce and apply a valid repair as a new schedule version.
9. Compare and restore versions.
10. Display all required KPIs and audit evidence.
11. Run as a connected React and FastAPI application on desktop and mobile.

## 15. Implementation Boundary

The prototype is academically honest: it demonstrates a real connected scheduling and repair pipeline, but it does not claim research-level optimization superiority. The baseline and repair modules expose stable interfaces so CP2 can replace them with OR-Tools, ALNS, or another advanced optimizer without redesigning the frontend, persistence layer, or evidence workflow.
