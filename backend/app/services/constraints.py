from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Room:
    id: int
    name: str
    capacity: int


@dataclass(frozen=True)
class Timeslot:
    id: int
    day: str
    start: str
    end: str


@dataclass(frozen=True)
class ScheduledClass:
    id: int
    course_code: str
    section: str
    enrollment: int
    faculty_id: int
    allowed_rooms: tuple[int, ...]
    allowed_timeslots: tuple[int, ...]
    student_ids: tuple[int, ...]


@dataclass(frozen=True)
class PlacementCandidate:
    class_id: int
    room_id: int
    timeslot_id: int


@dataclass(frozen=True)
class Problem:
    rooms: dict[int, Room]
    timeslots: dict[int, Timeslot]
    classes: dict[int, ScheduledClass]


@dataclass(frozen=True)
class Violation:
    code: str
    severity: str
    affected_entities: tuple
    rule: str
    explanation: str
    affected_count: int = 1

    def to_dict(self):
        value = asdict(self)
        value["affected_entities"] = list(self.affected_entities)
        return value


@dataclass(frozen=True)
class ScoreBreakdown:
    total: int = 0
    student_preference: int = 0
    faculty_preference: int = 0
    compactness: int = 0
    section_balance: int = 0
    room_fit: int = 0
    late_classes: int = 0
    room_changes: int = 0


RULES = {
    "ROOM_COLLISION": "A room cannot host more than one class at the same time.",
    "FACULTY_COLLISION": "A faculty member cannot teach two classes at the same time.",
    "STUDENT_COLLISION": "A student cannot attend two allocated classes at the same time.",
    "ROOM_CAPACITY": "Room capacity must meet class enrollment.",
    "DISALLOWED_PLACEMENT": "A class must use an allowed time and room.",
}


def check_hard_constraints(problem: Problem, placements: dict[int, PlacementCandidate]):
    violations: list[Violation] = []
    items = list(placements.values())
    for placement in items:
        item = problem.classes[placement.class_id]
        if placement.room_id not in item.allowed_rooms or placement.timeslot_id not in item.allowed_timeslots:
            violations.append(Violation("DISALLOWED_PLACEMENT", "hard", (item.course_code,), RULES["DISALLOWED_PLACEMENT"], f"{item.course_code} is outside its allowed room or time domain."))
            continue
        room = problem.rooms[placement.room_id]
        if room.capacity < item.enrollment:
            violations.append(Violation("ROOM_CAPACITY", "hard", (item.course_code, room.name), RULES["ROOM_CAPACITY"], f"{room.name} seats {room.capacity}, but {item.course_code} needs {item.enrollment}."))
    for index, left in enumerate(items):
        for right in items[index + 1 :]:
            if left.timeslot_id != right.timeslot_id:
                continue
            lc, rc = problem.classes[left.class_id], problem.classes[right.class_id]
            if left.room_id == right.room_id:
                violations.append(Violation("ROOM_COLLISION", "hard", (lc.course_code, rc.course_code), RULES["ROOM_COLLISION"], "Two classes use the same room and timeslot."))
            if lc.faculty_id == rc.faculty_id:
                violations.append(Violation("FACULTY_COLLISION", "hard", (lc.course_code, rc.course_code), RULES["FACULTY_COLLISION"], "The same faculty member is assigned twice."))
            shared = set(lc.student_ids) & set(rc.student_ids)
            if shared:
                violations.append(Violation("STUDENT_COLLISION", "hard", (lc.course_code, rc.course_code), RULES["STUDENT_COLLISION"], f"{len(shared)} students are assigned to overlapping classes.", len(shared)))
    return violations


def score_soft_constraints(problem: Problem, placements: dict[int, PlacementCandidate], weights: dict[str, int] | None = None):
    weights = weights or {}
    late = 0
    fit = 0
    for candidate in placements.values():
        cls = problem.classes[candidate.class_id]
        room = problem.rooms[candidate.room_id]
        slot = problem.timeslots[candidate.timeslot_id]
        if slot.start >= "15:00":
            late += weights.get("late_classes", 1)
        fit += max(0, room.capacity - cls.enrollment) // 10 * weights.get("room_fit", 1)
    return ScoreBreakdown(total=late + fit, late_classes=late, room_fit=fit)

