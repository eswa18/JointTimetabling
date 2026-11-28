from app.services.constraints import (
    PlacementCandidate,
    Problem,
    Room,
    ScheduledClass,
    Timeslot,
    check_hard_constraints,
    score_soft_constraints,
)


def build_problem():
    return Problem(
        rooms={1: Room(1, "C-201", 30), 2: Room(2, "C-202", 60)},
        timeslots={1: Timeslot(1, "Monday", "09:00", "10:00"), 2: Timeslot(2, "Monday", "10:00", "11:00")},
        classes={
            1: ScheduledClass(1, "CS301", "A", 40, 1, (1, 2), (1, 2), (1, 2, 3)),
            2: ScheduledClass(2, "MA204", "A", 20, 1, (1, 2), (1, 2), (2, 3, 4)),
        },
    )


def test_hard_constraints_report_collisions_capacity_and_domain():
    problem = build_problem()
    placements = {
        1: PlacementCandidate(1, 1, 1),
        2: PlacementCandidate(2, 1, 1),
    }
    codes = {item.code for item in check_hard_constraints(problem, placements)}
    assert {"ROOM_COLLISION", "FACULTY_COLLISION", "STUDENT_COLLISION", "ROOM_CAPACITY"} <= codes

    outside = {1: PlacementCandidate(1, 99, 2)}
    assert "DISALLOWED_PLACEMENT" in {item.code for item in check_hard_constraints(problem, outside)}


def test_soft_score_respects_zero_weights_and_empty_input():
    problem = build_problem()
    assert score_soft_constraints(problem, {}, {"late_classes": 0}).total == 0

