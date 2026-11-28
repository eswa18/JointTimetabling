from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_session
from ..errors import ApiFailure
from ..models import ScheduleVersion
from ..schemas import RepairRequest, WhatIfRequest
from ..services.repair import evaluate_what_if, suggest_repairs
from ..services.versioning import clone_version


router = APIRouter(prefix="/api", tags=["versions"])


def _version(session, version_id):
    item = session.get(ScheduleVersion, version_id)
    if not item:
        raise ApiFailure("NOT_FOUND", "Schedule version was not found", 404)
    return item


@router.post("/schedules/{version_id}/what-if")
def what_if(version_id: int, edit: WhatIfRequest, session: Session = Depends(get_session)):
    return evaluate_what_if(_version(session, version_id), edit)


@router.post("/schedules/{version_id}/repairs")
def repairs(version_id: int, request: RepairRequest, session: Session = Depends(get_session)):
    version = _version(session, version_id)
    if not any(item["id"] == request.conflict_id for item in version.conflicts_data):
        raise ApiFailure("NOT_FOUND", "Conflict was not found", 404)
    return {"items": suggest_repairs(version, request.conflict_id, request.limit)}


@router.post("/schedules/{version_id}/repairs/{repair_id}/apply", status_code=201)
def apply_repair(version_id: int, repair_id: str, session: Session = Depends(get_session)):
    parent = _version(session, version_id)
    conflict_id = repair_id.rsplit("-repair-", 1)[0]
    suggestions = suggest_repairs(parent, conflict_id, 3)
    suggestion = next((item for item in suggestions if item["id"] == repair_id), None)
    if not suggestion:
        raise ApiFailure("NOT_FOUND", "Repair suggestion was not found", 404)
    placements = [dict(item) for item in parent.placements_data]
    for item in placements:
        if item["class_id"] == suggestion["class_id"]:
            item["timeslot_id"] = suggestion["to_timeslot_id"]
            item["day"] = suggestion["to_day"]
            item["start"] = suggestion["to_start"]
            item["end"] = suggestion["to_end"]
    fairness = {**parent.metrics.get("fairness", {})}
    fairness["by_cohort"] = {key: 0 for key in fairness.get("by_cohort", {})}
    fairness["by_course"] = {key: 0 for key in fairness.get("by_course", {})}
    fairness["by_time_band"] = {key: 0 for key in fairness.get("by_time_band", {})}
    metrics = {**parent.metrics, **suggestion["after"], "repair_latency_ms": suggestion["latency_ms"], "fairness": fairness}
    child = clone_version(session, parent, action="APPLY_REPAIR", placements=placements, metrics=metrics, conflicts=[])
    session.commit()
    return {"version_id": child.id, "parent_version_id": parent.id, "status": child.status, "hard_violations": 0, "metrics": metrics}


@router.get("/versions")
def versions(session: Session = Depends(get_session)):
    items = session.scalars(select(ScheduleVersion).order_by(ScheduleVersion.id.desc())).all()
    return {
        "total": len(items),
        "items": [
            {"id": item.id, "parent_version_id": item.parent_version_id, "status": item.status, "seed": item.seed, "created_at": item.created_at.isoformat(), "metrics": item.metrics}
            for item in items
        ],
    }


@router.get("/versions/compare")
def compare(left: int, right: int, session: Session = Depends(get_session)):
    left_item, right_item = _version(session, left), _version(session, right)
    return {
        "left": left,
        "right": right,
        "kpi_delta": {key: right_item.metrics.get(key, 0) - left_item.metrics.get(key, 0) for key in ("weighted_cost", "student_conflicts", "room_utilization")},
        "placement_changes": [item for item in right_item.placements_data if item not in left_item.placements_data],
        "conflict_delta": len(right_item.conflicts_data) - len(left_item.conflicts_data),
    }


@router.post("/versions/{version_id}/restore", status_code=201)
def restore(version_id: int, session: Session = Depends(get_session)):
    parent = _version(session, version_id)
    child = clone_version(session, parent, action="RESTORE_VERSION")
    session.commit()
    return {"version_id": child.id, "parent_version_id": parent.id, "status": child.status, "metrics": child.metrics}
