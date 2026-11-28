from ..models import AuditEvent, ScheduleVersion


def clone_version(session, parent, *, action: str, placements=None, metrics=None, conflicts=None, role="Admin"):
    child = ScheduleVersion(
        dataset_id=parent.dataset_id,
        parent_version_id=parent.id,
        seed=parent.seed,
        status="accepted",
        configuration=parent.configuration,
        placements_data=placements if placements is not None else parent.placements_data,
        allocations_data=parent.allocations_data,
        metrics=metrics if metrics is not None else parent.metrics,
        conflicts_data=conflicts if conflicts is not None else parent.conflicts_data,
    )
    session.add(child)
    session.flush()
    session.add(AuditEvent(version_id=child.id, role=role, action=action, detail={"parent_version_id": parent.id}))
    return child

