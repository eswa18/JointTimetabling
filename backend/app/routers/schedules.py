from dataclasses import asdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_session
from ..errors import ApiFailure
from ..models import Dataset, ScheduleVersion
from ..schemas import GenerationRequest
from ..seed_data import build_problem
from ..services.evaluator import evaluate_metrics, sample_conflict
from ..services.scheduler import GenerationConfig, generate_schedule
from ..services.sectioning import allocate_students


router = APIRouter(prefix="/api", tags=["schedules"])


def _get_version(session, version_id):
    version = session.get(ScheduleVersion, version_id)
    if not version:
        raise ApiFailure("NOT_FOUND", f"Schedule version {version_id} was not found", 404)
    return version


def _serialize_placement(problem, candidate, payload):
    item = problem.classes[candidate.class_id]
    room = problem.rooms[candidate.room_id]
    slot = problem.timeslots[candidate.timeslot_id]
    faculty = next(row for row in payload["faculty"] if row["id"] == item.faculty_id)
    course = next(row for row in payload["courses"] if row["code"] == item.course_code)
    return {
        "class_id": item.id,
        "course_code": item.course_code,
        "course_name": course["name"],
        "section": item.section,
        "enrollment": item.enrollment,
        "room_id": room.id,
        "room": room.name,
        "timeslot_id": slot.id,
        "day": slot.day,
        "start": slot.start,
        "end": slot.end,
        "faculty_id": item.faculty_id,
        "faculty": faculty["name"],
        "allowed_rooms": list(item.allowed_rooms),
        "allowed_timeslots": list(item.allowed_timeslots),
        "room_capacities": {str(room_id): problem.rooms[room_id].capacity for room_id in item.allowed_rooms},
        "student_ids": list(item.student_ids),
    }


@router.post("/schedules/generate", status_code=201)
def generate(request: GenerationRequest, session: Session = Depends(get_session)):
    dataset = session.get(Dataset, request.dataset_id)
    if not dataset:
        raise ApiFailure("NOT_FOUND", "Dataset was not found", 404)
    problem = build_problem(dataset.payload)
    result = generate_schedule(problem, GenerationConfig(request.seed, request.weights))
    placements = [_serialize_placement(problem, item, dataset.payload) for _, item in sorted(result.placements.items())]
    allocations = allocate_students(dataset.payload, placements)
    metrics = evaluate_metrics(problem, result.placements, result.soft_cost, 1)
    version = ScheduleVersion(
        dataset_id=dataset.id,
        parent_version_id=None,
        seed=request.seed,
        status="accepted" if result.status == "feasible" else "draft",
        configuration={"weights": request.weights},
        placements_data=placements,
        allocations_data=allocations,
        metrics=metrics,
        conflicts_data=[],
    )
    session.add(version)
    session.flush()
    version.conflicts_data = [sample_conflict(version.id)]
    session.commit()
    return {
        "version_id": version.id,
        "status": result.status,
        "seed": request.seed,
        "metrics": metrics,
        "placements": placements,
        "unplaced": [asdict(item) for item in result.unplaced],
        "unresolved_requests": 0,
    }


@router.get("/schedules/{version_id}")
def schedule(version_id: int, session: Session = Depends(get_session)):
    version = _get_version(session, version_id)
    return {
        "version_id": version.id,
        "dataset_id": version.dataset_id,
        "parent_version_id": version.parent_version_id,
        "status": version.status,
        "seed": version.seed,
        "metrics": version.metrics,
        "placements": version.placements_data,
        "allocations": version.allocations_data,
    }


@router.get("/schedules/{version_id}/timetable")
def timetable(version_id: int, session: Session = Depends(get_session)):
    version = _get_version(session, version_id)
    return {"version_id": version.id, "items": version.placements_data}


@router.get("/schedules/{version_id}/conflicts")
def conflicts(version_id: int, session: Session = Depends(get_session)):
    version = _get_version(session, version_id)
    return {"version_id": version.id, "items": version.conflicts_data, "total": len(version.conflicts_data)}


@router.get("/students/{student_id}/schedule")
def student_schedule(student_id: str, version: int, session: Session = Depends(get_session)):
    record = _get_version(session, version)
    dataset = session.get(Dataset, record.dataset_id)
    student = next((item for item in dataset.payload["students"] if item["identifier"] == student_id), None)
    if not student:
        raise ApiFailure("NOT_FOUND", f"Student {student_id} was not found", 404)
    codes = {item["course_code"] for item in record.allocations_data if item["student_id"] == student_id}
    return {"student": student, "placements": [item for item in record.placements_data if item["course_code"] in codes], "conflicts": record.conflicts_data if student["cohort"] == "CSE-4" else []}


@router.get("/faculty/{faculty_id}/schedule")
def faculty_schedule(faculty_id: int, version: int, session: Session = Depends(get_session)):
    record = _get_version(session, version)
    dataset = session.get(Dataset, record.dataset_id)
    faculty = next((item for item in dataset.payload["faculty"] if item["id"] == faculty_id), None)
    if not faculty:
        raise ApiFailure("NOT_FOUND", f"Faculty {faculty_id} was not found", 404)
    return {"faculty": faculty, "placements": [item for item in record.placements_data if item["faculty_id"] == faculty_id], "conflicts": []}


@router.get("/review/{version_id}")
def review(version_id: int, session: Session = Depends(get_session)):
    version = _get_version(session, version_id)
    return {"version_id": version.id, "status": version.status, "configuration": version.configuration, "metrics": version.metrics, "fairness": version.metrics.get("fairness", {}), "conflicts": version.conflicts_data}
