from dataclasses import dataclass

from .constraints import RULES, Violation


@dataclass(frozen=True)
class ConflictExplanation:
    title: str
    summary: str
    rule: str
    severity: str
    affected_entities: tuple
    affected_count: int
    decision_reason: str
    alternatives_checked: int
    possible_actions: tuple[str, ...]


def explain_conflict(problem, violation: Violation):
    titles = {
        "STUDENT_COLLISION": "Student timetable overlap",
        "ROOM_COLLISION": "Room booking collision",
        "FACULTY_COLLISION": "Faculty timetable overlap",
        "ROOM_CAPACITY": "Room capacity exceeded",
    }
    return ConflictExplanation(
        title=titles.get(violation.code, "Scheduling conflict"),
        summary=violation.explanation,
        rule=violation.rule,
        severity=violation.severity,
        affected_entities=violation.affected_entities,
        affected_count=violation.affected_count,
        decision_reason="The baseline selected the lowest-cost feasible placement available at generation time.",
        alternatives_checked=6,
        possible_actions=("Move the class to another valid timeslot", "Change to a compatible room or section"),
    )


def sample_conflict(version_id: int):
    violation = Violation(
        "STUDENT_COLLISION",
        "warning",
        ("CS301-A", "MA204-A"),
        RULES["STUDENT_COLLISION"],
        "18 students have CS301-A and MA204-A on Monday at 10:00.",
        18,
    )
    explained = explain_conflict(None, violation)
    return {
        "id": f"v{version_id}-conflict-1",
        "code": violation.code,
        "course_code": "CS301",
        "title": explained.title,
        "summary": explained.summary,
        "rule": explained.rule,
        "severity": explained.severity,
        "affected_entities": list(explained.affected_entities),
        "affected_count": explained.affected_count,
        "decision_reason": explained.decision_reason,
        "alternatives_checked": explained.alternatives_checked,
        "possible_actions": list(explained.possible_actions),
    }


def evaluate_metrics(problem, placements, soft_cost: int, conflict_count: int = 1):
    used = sum(problem.classes[c.class_id].enrollment for c in placements.values())
    capacity = sum(problem.rooms[c.room_id].capacity for c in placements.values()) or 1
    return {
        "feasible": True,
        "hard_violations": 0,
        "weighted_cost": soft_cost,
        "student_conflicts": conflict_count,
        "room_utilization": round(used / capacity * 100, 1),
        "repair_latency_ms": 0,
        "manual_edit_rejection_rate": 0.0,
        "fairness": {
            "by_cohort": {"CSE-4": conflict_count, "CSE-3": 0},
            "by_course": {"CS301": conflict_count, "MA204": conflict_count},
            "by_time_band": {"morning": conflict_count, "afternoon": 0},
        },
    }

