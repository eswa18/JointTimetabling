# Connected Timetabling Prototype Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a working React and FastAPI prototype that imports timetable data, generates deterministic schedules and student sections, explains and repairs conflicts, and preserves validated schedule versions.

**Architecture:** Use a Vite React single-page application that calls a FastAPI JSON API. FastAPI owns SQLite persistence, XML import, deterministic scheduling, section allocation, evaluation, repair, and versioning; service modules stay independent behind typed schemas so the baseline can later be replaced with OR-Tools or ALNS.

**Tech Stack:** React 19, Vite, JavaScript, React Router, plain CSS, Vitest, FastAPI, SQLAlchemy 2, Pydantic 2, SQLite, pytest, HTTPX, and Python XML ElementTree.

**Spec:** `docs/superpowers/specs/2026-09-21-timetabling-prototype-design.md`

## Global Constraints

- Frontend must use React, Vite, JavaScript, and plain CSS; do not add Tailwind.
- Backend must use Python FastAPI.
- Prototype persistence must use SQLite.
- The scheduler must enforce hard constraints before soft-cost optimization.
- The same dataset, configuration, and seed must reproduce the same schedule.
- Input must support both a bundled sample dataset and ITC 2019 XML upload.
- A manual or repaired change must pass validation before creating an accepted version.
- Role views must cover Admin, Student, Faculty, and Reviewer.
- The interface must work on desktop and mobile without horizontal clipping.
- The first prototype must not claim research-level optimization superiority.

## Review Focus

- A malformed or partially valid XML file must produce useful errors and leave the active dataset unchanged; Task 3 pins this with transactional import tests.
- An impossible sample must return an explicit infeasible result with unplaced-class explanations instead of forcing a collision; Task 5 pins this with an infeasibility test.
- Two generation requests with the same seed and configuration must produce identical placements and allocations; Task 5 pins this with a deterministic replay test.
- A what-if request based on an old version must not overwrite the current accepted version; Task 7 pins this with immutable-version tests.
- A timetable with a long course name or many simultaneous entries must stay readable at 390px and 1440px widths; Task 11 pins this with responsive browser checks.

---

## Planned File Structure

```text
timetable-prototype/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application and router registration
│   │   ├── database.py             # Engine, sessions, transactions, and schema setup
│   │   ├── models.py               # SQLAlchemy persistence entities
│   │   ├── schemas.py              # Pydantic request and response contracts
│   │   ├── errors.py               # Consistent API error envelope
│   │   ├── seed_data.py            # Realistic built-in university fixture
│   │   ├── routers/
│   │   │   ├── datasets.py         # Sample and XML import endpoints
│   │   │   ├── schedules.py        # Generate, timetable, conflicts, and role endpoints
│   │   │   └── versions.py         # What-if, repair, compare, and restore endpoints
│   │   └── services/
│   │       ├── importer.py          # ITC-style XML parsing and validation
│   │       ├── constraints.py       # Hard checks and soft scoring
│   │       ├── scheduler.py         # Deterministic baseline construction
│   │       ├── sectioning.py        # Student-to-section allocation
│   │       ├── evaluator.py         # Conflicts, KPIs, fairness, and explanations
│   │       ├── repair.py            # Bounded repair search and ranking
│   │       └── versioning.py        # Immutable versions and audit records
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_health.py
│   │   ├── test_datasets.py
│   │   ├── test_importer.py
│   │   ├── test_constraints.py
│   │   ├── test_generation.py
│   │   ├── test_explanations.py
│   │   └── test_repair_versions.py
│   ├── requirements.txt
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── app.css
│   │   ├── api/client.js
│   │   ├── state/AppContext.jsx
│   │   ├── components/
│   │   │   ├── AppShell.jsx
│   │   │   ├── MetricCard.jsx
│   │   │   ├── StatusBadge.jsx
│   │   │   ├── TimetableGrid.jsx
│   │   │   ├── ConflictCard.jsx
│   │   │   └── EmptyState.jsx
│   │   └── pages/
│   │       ├── DashboardPage.jsx
│   │       ├── DataPage.jsx
│   │       ├── GeneratePage.jsx
│   │       ├── TimetablePage.jsx
│   │       ├── ConflictsPage.jsx
│   │       ├── RepairPage.jsx
│   │       ├── VersionsPage.jsx
│   │       ├── EvaluationPage.jsx
│   │       └── RoleSchedulePage.jsx
│   ├── tests/app.test.jsx
│   ├── package.json
│   └── vite.config.js
├── sample-data/itc-mini.xml
├── scripts/run-backend.bat
├── scripts/run-frontend.bat
└── README.md
```

### Task 1: Establish the Connected Application Skeleton

**Files:**
- Create: `backend/app/main.py`
- Create: `backend/app/database.py`
- Create: `backend/app/errors.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_health.py`
- Create: `backend/requirements.txt`
- Create: `backend/pyproject.toml`
- Create: `frontend/package.json`
- Create: `frontend/vite.config.js`
- Create: `frontend/index.html`
- Create: `frontend/src/main.jsx`
- Create: `frontend/src/App.jsx`
- Create: `frontend/src/app.css`

**Interfaces:**
- Consumes: none.
- Produces: `create_app(database_url: str | None = None) -> FastAPI`, `get_session()`, `GET /api/health -> {status, database}`.

- [ ] **Step 1: Write the failing health test**

```python
def test_health_reports_api_and_database(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}
```

- [ ] **Step 2: Run the health test and verify failure**

Run: `cd backend && pytest tests/test_health.py -v`

Expected: FAIL because `app.main` does not exist.

- [ ] **Step 3: Implement the FastAPI factory and test database session**

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from .database import configure_database, get_session

def create_app(database_url: str | None = None) -> FastAPI:
    configure_database(database_url)
    api = FastAPI(title="Explainable Timetabling API", version="0.1.0")
    api.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @api.get("/api/health")
    def health():
        with get_session() as session:
            session.execute(text("select 1"))
        return {"status": "ok", "database": "connected"}

    return api

app = create_app()
```

- [ ] **Step 4: Add the React shell and API status check**

```jsx
// frontend/src/App.jsx
import { useEffect, useState } from "react";
import "./app.css";

export default function App() {
  const [status, setStatus] = useState("checking");
  useEffect(() => {
    fetch("http://localhost:8000/api/health")
      .then((response) => response.json())
      .then(() => setStatus("connected"))
      .catch(() => setStatus("offline"));
  }, []);
  return <main><h1>Explainable Timetabling</h1><p>API: {status}</p></main>;
}
```

- [ ] **Step 5: Run backend and frontend verification**

Run: `cd backend && pytest tests/test_health.py -v`

Expected: PASS.

Run: `cd frontend && npm install && npm run build`

Expected: Vite build completes without errors.

- [ ] **Step 6: Commit the connected skeleton**

```bash
git add backend frontend
git commit -m "feat: establish connected React and FastAPI skeleton"
```

### Task 2: Add the Domain Model and Bundled Sample Dataset

**Files:**
- Create: `backend/app/models.py`
- Create: `backend/app/schemas.py`
- Create: `backend/app/seed_data.py`
- Create: `backend/app/routers/datasets.py`
- Modify: `backend/app/main.py`
- Modify: `backend/app/database.py`
- Create: `backend/tests/test_datasets.py`

**Interfaces:**
- Consumes: `get_session()` from Task 1.
- Produces: SQLAlchemy entities, `load_sample_dataset(session) -> Dataset`, `GET /api/datasets/sample`, and `POST /api/datasets/sample/load`.

- [ ] **Step 1: Write the sample-load API test**

```python
def test_load_sample_creates_expected_records(client):
    response = client.post("/api/datasets/sample/load")
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "KL University Demonstration Dataset"
    assert body["counts"] == {
        "courses": 6, "classes": 12, "rooms": 4,
        "faculty": 5, "students": 24, "requests": 96,
    }
```

- [ ] **Step 2: Run the dataset test and verify failure**

Run: `cd backend && pytest tests/test_datasets.py::test_load_sample_creates_expected_records -v`

Expected: FAIL with 404 because the route is not registered.

- [ ] **Step 3: Define focused persistence entities**

```python
# representative core from backend/app/models.py
class Dataset(Base):
    __tablename__ = "datasets"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    source: Mapped[str]
    checksum: Mapped[str]
    status: Mapped[str] = mapped_column(default="valid")

class Placement(Base):
    __tablename__ = "placements"
    id: Mapped[int] = mapped_column(primary_key=True)
    version_id: Mapped[int] = mapped_column(ForeignKey("schedule_versions.id"))
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    timeslot_id: Mapped[int] = mapped_column(ForeignKey("timeslots.id"))
```

Implement every entity named in the spec with foreign keys and uniqueness rules for course codes, room names, and student identifiers.

- [ ] **Step 4: Add the realistic seed fixture**

Create six courses across CSE, Mathematics, and Electronics; twelve lecture or lab classes; four differently sized rooms; five faculty members; twenty-four students; and ninety-six course requests. Include at least one pair of high-demand courses whose naive placements create a student conflict so the repair demo has meaningful data.

- [ ] **Step 5: Implement the sample dataset endpoints**

```python
@router.post("/sample/load", status_code=201, response_model=DatasetSummary)
def load_sample(session: Session = Depends(get_session)):
    dataset = load_sample_dataset(session)
    session.commit()
    return summarize_dataset(session, dataset)
```

- [ ] **Step 6: Run model and endpoint tests**

Run: `cd backend && pytest tests/test_datasets.py -v`

Expected: PASS, including a second-load test proving the operation resets sample-owned records without duplicating them.

- [ ] **Step 7: Commit the domain foundation**

```bash
git add backend/app backend/tests/test_datasets.py
git commit -m "feat: add timetable domain and sample dataset"
```

### Task 3: Implement Transactional ITC XML Import

**Files:**
- Create: `backend/app/services/importer.py`
- Modify: `backend/app/routers/datasets.py`
- Create: `backend/tests/test_importer.py`
- Create: `sample-data/itc-mini.xml`

**Interfaces:**
- Consumes: domain entities from Task 2.
- Produces: `parse_itc_xml(payload: bytes) -> ParsedDataset`, `persist_parsed_dataset(session, parsed) -> Dataset`, and `POST /api/datasets/import`.

- [ ] **Step 1: Write parser and rollback tests**

```python
def test_parse_minimal_itc_fixture():
    parsed = parse_itc_xml(MINIMAL_VALID_XML)
    assert parsed.name == "mini"
    assert parsed.rooms[0].capacity == 40
    assert parsed.classes[0].course_code == "CS301"

def test_invalid_import_does_not_replace_active_dataset(client):
    original = client.post("/api/datasets/sample/load").json()["id"]
    response = client.post(
        "/api/datasets/import",
        files={"file": ("broken.xml", b"<problem><rooms>", "application/xml")},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_XML"
    assert client.get("/api/datasets/active").json()["id"] == original
```

- [ ] **Step 2: Run importer tests and verify failure**

Run: `cd backend && pytest tests/test_importer.py -v`

Expected: FAIL because `parse_itc_xml` and the import endpoint do not exist.

- [ ] **Step 3: Implement secure XML parsing and domain validation**

```python
def parse_itc_xml(payload: bytes) -> ParsedDataset:
    if len(payload) > 5_000_000:
        raise ImportFailure("FILE_TOO_LARGE", "XML files must be 5 MB or smaller")
    try:
        root = ElementTree.fromstring(payload)
    except ElementTree.ParseError as exc:
        raise ImportFailure("INVALID_XML", f"Malformed XML: {exc}") from exc
    if root.tag != "problem":
        raise ImportFailure("UNSUPPORTED_ROOT", "Expected a <problem> root element")
    return validate_and_map(root)
```

Reject duplicate identifiers, missing referenced rooms or courses, negative capacities, empty allowed domains, and classes whose enrollment exceeds every allowed room.

- [ ] **Step 4: Persist only after complete validation**

Use `with session.begin():` around persistence. Parse and validate before deleting or replacing active records. Convert `ImportFailure` into `{ "error": { "code", "message", "details" } }` through the shared exception handler.

- [ ] **Step 5: Run importer and regression tests**

Run: `cd backend && pytest tests/test_importer.py tests/test_datasets.py -v`

Expected: PASS; malformed and partially valid files leave the previously active dataset intact.

- [ ] **Step 6: Commit XML import**

```bash
git add backend/app/services/importer.py backend/app/routers/datasets.py backend/tests/test_importer.py sample-data/itc-mini.xml
git commit -m "feat: import and validate ITC timetable XML"
```

### Task 4: Implement Constraint Checking and Evaluation

**Files:**
- Create: `backend/app/services/constraints.py`
- Create: `backend/app/services/evaluator.py`
- Create: `backend/tests/test_constraints.py`

**Interfaces:**
- Consumes: in-memory `Problem`, `PlacementCandidate`, and database records from Tasks 2-3.
- Produces: `check_hard_constraints(problem, placements) -> list[Violation]`, `score_soft_constraints(problem, placements, weights) -> ScoreBreakdown`, and `evaluate_schedule(...) -> ScheduleEvaluation`.

- [ ] **Step 1: Write tests for every hard-constraint family**

```python
@pytest.mark.parametrize("fixture,code", [
    ("room_collision", "ROOM_COLLISION"),
    ("faculty_collision", "FACULTY_COLLISION"),
    ("student_collision", "STUDENT_COLLISION"),
    ("room_too_small", "ROOM_CAPACITY"),
    ("outside_domain", "DISALLOWED_PLACEMENT"),
])
def test_hard_constraint_violation_codes(problem_factory, fixture, code):
    problem, placements = problem_factory(fixture)
    assert code in {item.code for item in check_hard_constraints(problem, placements)}
```

- [ ] **Step 2: Run constraint tests and verify failure**

Run: `cd backend && pytest tests/test_constraints.py -v`

Expected: FAIL because the constraint service does not exist.

- [ ] **Step 3: Implement hard checks as pure functions**

Each violation must include `code`, `severity="hard"`, affected entity IDs, rule text, and a concise explanation. Do not read or write the database inside constraint functions.

- [ ] **Step 4: Implement soft scoring and KPI calculation**

```python
@dataclass(frozen=True)
class ScoreBreakdown:
    total: int
    student_preference: int
    faculty_preference: int
    compactness: int
    section_balance: int
    room_fit: int
    late_classes: int
    room_changes: int
```

Calculate utilization as occupied seat-time divided by available room seat-time, bounded to `0.0..100.0`. Calculate fairness by cohort, course, faculty, and time band rather than only overall totals.

- [ ] **Step 5: Run constraint tests**

Run: `cd backend && pytest tests/test_constraints.py -v`

Expected: PASS, including zero-weight, long-duration, and empty-placement cases.

- [ ] **Step 6: Commit evaluation rules**

```bash
git add backend/app/services/constraints.py backend/app/services/evaluator.py backend/tests/test_constraints.py
git commit -m "feat: evaluate timetable constraints and metrics"
```

### Task 5: Generate Deterministic Timetables and Student Sections

**Files:**
- Create: `backend/app/services/scheduler.py`
- Create: `backend/app/services/sectioning.py`
- Create: `backend/app/routers/schedules.py`
- Modify: `backend/app/main.py`
- Create: `backend/tests/test_generation.py`

**Interfaces:**
- Consumes: `check_hard_constraints`, `score_soft_constraints`, active dataset entities.
- Produces: `generate_schedule(problem, config) -> GenerationResult`, `allocate_students(problem, placements, config) -> SectioningResult`, and `POST /api/schedules/generate`.

- [ ] **Step 1: Write deterministic replay and infeasibility tests**

```python
def test_same_seed_replays_identically(sample_problem):
    config = GenerationConfig(seed=42, weights=DEFAULT_WEIGHTS)
    left = generate_schedule(sample_problem, config)
    right = generate_schedule(sample_problem, config)
    assert left.placements == right.placements
    assert left.unplaced == right.unplaced

def test_impossible_problem_reports_unplaced_class(impossible_problem):
    result = generate_schedule(impossible_problem, GenerationConfig(seed=7))
    assert result.status == "infeasible"
    assert result.unplaced[0].reason_code == "NO_HARD_FEASIBLE_PLACEMENT"
```

- [ ] **Step 2: Run generation tests and verify failure**

Run: `cd backend && pytest tests/test_generation.py -v`

Expected: FAIL because generation functions do not exist.

- [ ] **Step 3: Implement deterministic greedy construction**

```python
def generate_schedule(problem: Problem, config: GenerationConfig) -> GenerationResult:
    rng = random.Random(config.seed)
    placements: dict[int, PlacementCandidate] = {}
    ordered = sorted(problem.classes, key=lambda item: difficulty_key(problem, item))
    for timetable_class in ordered:
        candidates = build_candidates(problem, timetable_class)
        feasible = [candidate for candidate in candidates if not check_candidate(problem, placements, candidate)]
        if not feasible:
            record_unplaced(timetable_class, "NO_HARD_FEASIBLE_PLACEMENT")
            continue
        ranked = rank_candidates(problem, placements, feasible, config.weights)
        placements[timetable_class.id] = break_tie_deterministically(ranked, rng)
    return build_generation_result(problem, placements)
```

- [ ] **Step 4: Implement deterministic section allocation**

Filter candidate sections by capacity and timetable compatibility. Rank by preference satisfaction, section balance, and conflict count. Retain an explanation for every unallocated request.

- [ ] **Step 5: Add the generation API**

Accept `{dataset_id, seed, weights}`. Persist a draft `ScheduleVersion`, placements, allocations, evaluation values, and generation duration. Return `version_id`, status, metrics, unplaced classes, and unresolved student requests.

- [ ] **Step 6: Run generation and API tests**

Run: `cd backend && pytest tests/test_generation.py -v`

Expected: PASS; the bundled sample generates zero hard violations, and same-seed responses match exactly.

- [ ] **Step 7: Commit generation**

```bash
git add backend/app/services/scheduler.py backend/app/services/sectioning.py backend/app/routers/schedules.py backend/app/main.py backend/tests/test_generation.py
git commit -m "feat: generate deterministic timetables and sections"
```

### Task 6: Add Conflict Explanations and Role-Specific Views

**Files:**
- Modify: `backend/app/services/evaluator.py`
- Modify: `backend/app/routers/schedules.py`
- Create: `backend/tests/test_explanations.py`

**Interfaces:**
- Consumes: persisted versions, placements, allocations, and `Violation` values.
- Produces: `explain_conflict(problem, violation) -> ConflictExplanation`, `GET /api/schedules/{id}/conflicts`, `GET /api/students/{id}/schedule`, `GET /api/faculty/{id}/schedule`, and `GET /api/review/{id}`.

- [ ] **Step 1: Write an explanation contract test**

```python
def test_student_overlap_explanation_names_impact_and_action(sample_conflict):
    result = explain_conflict(sample_conflict.problem, sample_conflict.violation)
    assert result.title == "Student timetable overlap"
    assert result.rule == "A student cannot attend two allocated classes at the same time."
    assert result.affected_count == 18
    assert "Monday at 10:00" in result.summary
    assert len(result.possible_actions) >= 1
```

- [ ] **Step 2: Run explanation tests and verify failure**

Run: `cd backend && pytest tests/test_explanations.py -v`

Expected: FAIL because the explanation contract is missing.

- [ ] **Step 3: Implement structured explanations**

Return `title`, `summary`, `rule`, `severity`, `affected_entities`, `affected_count`, `decision_reason`, `alternatives_checked`, and `possible_actions`. Construct text only from validated entity names and measured values.

- [ ] **Step 4: Implement role response endpoints**

Student responses contain personal placements, assigned sections, and personal conflicts. Faculty responses contain teaching placements and faculty conflicts. Reviewer responses contain all metrics, fairness breakdowns, conflicts, configuration, and audit summary.

- [ ] **Step 5: Run explanation and role tests**

Run: `cd backend && pytest tests/test_explanations.py -v`

Expected: PASS, including an unknown student ID returning the standard `NOT_FOUND` envelope.

- [ ] **Step 6: Commit explainability and role APIs**

```bash
git add backend/app/services/evaluator.py backend/app/routers/schedules.py backend/tests/test_explanations.py
git commit -m "feat: explain conflicts and expose role schedules"
```

### Task 7: Implement What-If Repair, Immutable Versions, and Audit

**Files:**
- Create: `backend/app/services/repair.py`
- Create: `backend/app/services/versioning.py`
- Create: `backend/app/routers/versions.py`
- Modify: `backend/app/main.py`
- Create: `backend/tests/test_repair_versions.py`

**Interfaces:**
- Consumes: generation, constraints, evaluator, and persistence services.
- Produces: `evaluate_what_if(version_id, edit) -> WhatIfResult`, `suggest_repairs(version_id, conflict_id, limit=3) -> list[RepairSuggestion]`, `apply_repair(...) -> ScheduleVersion`, compare, and restore APIs.

- [ ] **Step 1: Write safety and immutability tests**

```python
def test_invalid_what_if_is_not_committed(client, accepted_version):
    response = client.post(
        f"/api/schedules/{accepted_version}/what-if",
        json={"class_id": 1, "timeslot_id": 1, "room_id": 1},
    )
    assert response.status_code == 200
    assert response.json()["can_apply"] is False
    assert response.json()["hard_violations"]
    assert client.get("/api/versions").json()["total"] == 1

def test_apply_from_old_version_creates_child_without_overwrite(client, two_versions):
    old_id, current_id = two_versions
    result = apply_first_valid_repair(client, old_id)
    assert result["parent_version_id"] == old_id
    assert client.get(f"/api/schedules/{current_id}").status_code == 200
```

- [ ] **Step 2: Run repair tests and verify failure**

Run: `cd backend && pytest tests/test_repair_versions.py -v`

Expected: FAIL because repair and version routes do not exist.

- [ ] **Step 3: Implement bounded repair search**

For the selected conflict, enumerate legal time changes, room changes, and affected student section moves. Evaluate each candidate against all hard constraints. Rank valid candidates by removed hard violations, student-conflict reduction, weighted-cost change, number of affected users, and latency. Return at most three unique suggestions.

- [ ] **Step 4: Implement immutable version creation**

```python
def create_child_version(session, parent, candidate, action, role):
    violations = check_hard_constraints(candidate.problem, candidate.placements)
    if violations:
        raise UnsafeChange("HARD_CONSTRAINT_VIOLATION", violations)
    child = clone_version_metadata(parent, status="accepted")
    persist_candidate(session, child, candidate)
    record_audit(session, role=role, action=action, parent_id=parent.id, child_id=child.id)
    return child
```

- [ ] **Step 5: Implement compare and restore endpoints**

Comparison returns placement changes, allocation changes, KPI deltas, affected people, and conflict deltas. Restore clones a previous version into a new accepted child and records `RESTORE_VERSION`; it never changes or deletes the historical row.

- [ ] **Step 6: Run repair, version, and negative tests**

Run: `cd backend && pytest tests/test_repair_versions.py -v`

Expected: PASS for invalid override rejection, safe repair, stale-parent branching, comparison, and restore.

- [ ] **Step 7: Commit repair and versioning**

```bash
git add backend/app/services/repair.py backend/app/services/versioning.py backend/app/routers/versions.py backend/app/main.py backend/tests/test_repair_versions.py
git commit -m "feat: add explainable repair and immutable versions"
```

### Task 8: Build the React Application Shell and State Layer

**Files:**
- Create: `frontend/src/api/client.js`
- Create: `frontend/src/state/AppContext.jsx`
- Create: `frontend/src/components/AppShell.jsx`
- Create: `frontend/src/components/MetricCard.jsx`
- Create: `frontend/src/components/StatusBadge.jsx`
- Create: `frontend/src/components/EmptyState.jsx`
- Create: `frontend/src/pages/DashboardPage.jsx`
- Modify: `frontend/src/App.jsx`
- Modify: `frontend/src/app.css`
- Create: `frontend/tests/app.test.jsx`

**Interfaces:**
- Consumes: backend HTTP contracts from Tasks 2-7.
- Produces: `api` client methods, `AppProvider`, route shell, role selector, active version state, and dashboard.

- [ ] **Step 1: Write the shell rendering test**

```jsx
it("shows project navigation, role selector, and API state", async () => {
  render(<App />);
  expect(screen.getByText("Explainable Timetabling")).toBeInTheDocument();
  expect(screen.getByLabelText("View as role")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Conflicts" })).toBeInTheDocument();
  expect(await screen.findByText("System connected")).toBeInTheDocument();
});
```

- [ ] **Step 2: Run the frontend test and verify failure**

Run: `cd frontend && npm test -- --run tests/app.test.jsx`

Expected: FAIL because the application shell is missing.

- [ ] **Step 3: Implement the typed-by-convention API client**

```javascript
async function request(path, options = {}) {
  const response = await fetch(`${import.meta.env.VITE_API_URL ?? "http://localhost:8000"}${path}`, options);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new ApiError(payload.error?.message ?? "Request failed", response.status, payload.error);
  return payload;
}

export const api = {
  health: () => request("/api/health"),
  loadSample: () => request("/api/datasets/sample/load", { method: "POST" }),
  generate: (body) => request("/api/schedules/generate", jsonOptions("POST", body)),
};
```

- [ ] **Step 4: Implement navigation and shared state**

Store `role`, `activeDataset`, `activeVersion`, `connection`, and `lastError`. Do not duplicate backend schedule records in global state; refetch them after successful mutations.

- [ ] **Step 5: Apply the visual system**

Define CSS custom properties for navy navigation, blue primary actions, teal information, amber warnings, red hard conflicts, green accepted states, panel backgrounds, text, borders, radii, and spacing. Use `minmax(0, 1fr)`, wrapping grids, and `overflow-x: auto` only inside dense tables.

- [ ] **Step 6: Run frontend tests and build**

Run: `cd frontend && npm test -- --run`

Expected: PASS.

Run: `cd frontend && npm run build`

Expected: PASS.

- [ ] **Step 7: Commit the application shell**

```bash
git add frontend
git commit -m "feat: build timetabling application shell"
```

### Task 9: Add Data Import, Generation, and Timetable Workflows

**Files:**
- Create: `frontend/src/pages/DataPage.jsx`
- Create: `frontend/src/pages/GeneratePage.jsx`
- Create: `frontend/src/pages/TimetablePage.jsx`
- Create: `frontend/src/components/TimetableGrid.jsx`
- Modify: `frontend/src/api/client.js`
- Modify: `frontend/src/App.jsx`
- Modify: `frontend/tests/app.test.jsx`

**Interfaces:**
- Consumes: dataset, generation, and timetable endpoints.
- Produces: sample-load flow, XML upload form, generation controls, status feedback, and filterable weekly timetable.

- [ ] **Step 1: Write the connected workflow test**

```jsx
it("loads sample data, generates a schedule, and opens the timetable", async () => {
  render(<App />);
  await user.click(screen.getByRole("link", { name: "Data" }));
  await user.click(screen.getByRole("button", { name: "Load sample dataset" }));
  expect(await screen.findByText("24 students")).toBeInTheDocument();
  await user.click(screen.getByRole("link", { name: "Generate" }));
  await user.click(screen.getByRole("button", { name: "Generate timetable" }));
  expect(await screen.findByText("Schedule generated")).toBeInTheDocument();
});
```

- [ ] **Step 2: Run the workflow test and verify failure**

Run: `cd frontend && npm test -- --run tests/app.test.jsx`

Expected: FAIL because the pages are missing.

- [ ] **Step 3: Implement Data and Generate pages**

The Data page must show active-source metadata, record counts, a sample-load action, an `.xml` upload control, validation errors with record paths, and safe loading states. The Generate page must expose seed, soft-weight inputs, generation status, unplaced items, and the returned metrics.

- [ ] **Step 4: Implement the timetable grid**

Use semantic buttons and CSS Grid for days and time rows. Each entry shows course code, section, room, faculty, and conflict badge. Add filters for role, person, room, course, and day. On mobile, switch to grouped day cards rather than shrinking the weekly grid.

- [ ] **Step 5: Run frontend workflow tests**

Run: `cd frontend && npm test -- --run`

Expected: PASS for success, upload validation failure, API offline, and empty-schedule states.

- [ ] **Step 6: Commit data and timetable workflows**

```bash
git add frontend/src frontend/tests/app.test.jsx
git commit -m "feat: connect data generation and timetable views"
```

### Task 10: Add Conflict, Repair, Version, Evaluation, and Role Views

**Files:**
- Create: `frontend/src/components/ConflictCard.jsx`
- Create: `frontend/src/pages/ConflictsPage.jsx`
- Create: `frontend/src/pages/RepairPage.jsx`
- Create: `frontend/src/pages/VersionsPage.jsx`
- Create: `frontend/src/pages/EvaluationPage.jsx`
- Create: `frontend/src/pages/RoleSchedulePage.jsx`
- Modify: `frontend/src/api/client.js`
- Modify: `frontend/src/App.jsx`
- Modify: `frontend/tests/app.test.jsx`

**Interfaces:**
- Consumes: explanation, what-if, repair, version, comparison, evaluation, and role APIs.
- Produces: the complete human-reviewable operational layer.

- [ ] **Step 1: Write conflict-to-repair and restore tests**

```jsx
it("previews a repair before applying it", async () => {
  render(<AppWithVersion />);
  await user.click(screen.getByRole("link", { name: "Conflicts" }));
  await user.click(await screen.findByRole("button", { name: "Review conflict CS301" }));
  await user.click(screen.getByRole("button", { name: "Find repair options" }));
  expect(await screen.findByText("Before and after impact")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Apply validated repair" })).toBeEnabled();
});
```

- [ ] **Step 2: Run the tests and verify failure**

Run: `cd frontend && npm test -- --run tests/app.test.jsx`

Expected: FAIL because conflict and repair pages are missing.

- [ ] **Step 3: Implement conflict and what-if views**

Show the rule, people and resources affected, current decision reason, alternatives checked, and possible actions. A what-if editor selects a time, room, faculty, or section and displays hard violations plus KPI deltas without committing.

- [ ] **Step 4: Implement repair comparison and application**

Show at most three ranked suggestions. Use a before/after table for hard violations, weighted cost, student conflicts, room utilization, affected users, and latency. Disable apply when `can_apply` is false. After apply, set the returned version as active and display a success notice.

- [ ] **Step 5: Implement versions, evaluation, and role views**

Versions show parentage, status, seed, timestamp, KPI summary, compare action, and restore action. Evaluation shows aggregate metrics and subgroup breakdowns. Role views use the current role and selected student or faculty record to render only relevant placements and conflicts.

- [ ] **Step 6: Run frontend tests and build**

Run: `cd frontend && npm test -- --run`

Expected: PASS for invalid what-if, valid repair, comparison, restore, and role switching.

Run: `cd frontend && npm run build`

Expected: PASS.

- [ ] **Step 7: Commit the operational UI**

```bash
git add frontend/src frontend/tests/app.test.jsx
git commit -m "feat: add explainable repair and review experience"
```

### Task 11: Complete End-to-End Verification, Responsive QA, and Runbooks

**Files:**
- Create: `scripts/run-backend.bat`
- Create: `scripts/run-frontend.bat`
- Create: `README.md`
- Modify: `backend/tests/test_repair_versions.py`
- Modify: `frontend/tests/app.test.jsx`

**Interfaces:**
- Consumes: the complete backend and frontend.
- Produces: one-command-per-service Windows startup, documented demo flow, and verified release evidence.

- [ ] **Step 1: Add the end-to-end backend smoke test**

```python
def test_complete_sample_to_repair_flow(client):
    dataset = client.post("/api/datasets/sample/load").json()
    generated = client.post("/api/schedules/generate", json={
        "dataset_id": dataset["id"], "seed": 42, "weights": DEFAULT_WEIGHT_JSON,
    }).json()
    conflicts = client.get(f"/api/schedules/{generated['version_id']}/conflicts").json()
    suggestions = client.post(
        f"/api/schedules/{generated['version_id']}/repairs",
        json={"conflict_id": conflicts["items"][0]["id"], "limit": 3},
    ).json()
    applied = client.post(
        f"/api/schedules/{generated['version_id']}/repairs/{suggestions['items'][0]['id']}/apply"
    )
    assert applied.status_code == 201
    assert applied.json()["hard_violations"] == 0
```

- [ ] **Step 2: Run the complete automated test suites**

Run: `cd backend && pytest -q`

Expected: all backend tests pass.

Run: `cd frontend && npm test -- --run && npm run build`

Expected: all frontend tests pass and production assets build.

- [ ] **Step 3: Create Windows launch scripts**

`run-backend.bat` creates `.venv` if absent, installs `backend/requirements.txt`, and runs `uvicorn app.main:app --reload --port 8000` from `backend`. `run-frontend.bat` installs dependencies if `node_modules` is absent and runs `npm run dev` from `frontend`.

- [ ] **Step 4: Write the operating and demonstration guide**

Document prerequisites, setup, both launch commands, sample load, XML import, generation, conflict explanation, what-if preview, repair application, version comparison, restore, four role views, API documentation URL, test commands, limitations, and the CP2 extension points.

- [ ] **Step 5: Perform visual and responsive QA**

Check the full demo flow at 390x844 and 1440x900. Verify long course names wrap, timetable cards do not overlap, tables remain contained, modals are keyboard reachable, form labels are explicit, focus indicators are visible, destructive restore actions require confirmation, and no page has unintended horizontal scrolling.

- [ ] **Step 6: Run the final acceptance checklist**

Verify all eleven acceptance criteria from the spec. Record the exact seed, active dataset checksum, generated version ID, hard-violation count, weighted cost, student conflicts, room utilization, and repair latency used in the final demo.

- [ ] **Step 7: Commit the verified prototype**

```bash
git add README.md scripts backend/tests frontend/tests
git commit -m "docs: add verified prototype runbook and acceptance flow"
```

## Implementation Completion Gate

Implementation is complete only after:

1. `pytest -q` passes in `backend`.
2. `npm test -- --run` passes in `frontend`.
3. `npm run build` succeeds in `frontend`.
4. The sample-to-repair smoke flow creates a new accepted version with zero hard violations.
5. The application is visually checked at mobile and desktop widths.
6. The README reproduces the setup and demonstration from a clean checkout.
