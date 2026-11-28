import random
from dataclasses import dataclass, field

from .constraints import PlacementCandidate, Problem, check_hard_constraints, score_soft_constraints


@dataclass(frozen=True)
class GenerationConfig:
    seed: int = 42
    weights: dict[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class UnplacedClass:
    class_id: int
    course_code: str
    reason_code: str
    explanation: str


@dataclass(frozen=True)
class GenerationResult:
    status: str
    placements: dict[int, PlacementCandidate]
    unplaced: tuple[UnplacedClass, ...]
    soft_cost: int


def generate_schedule(problem: Problem, config: GenerationConfig):
    rng = random.Random(config.seed)
    placements: dict[int, PlacementCandidate] = {}
    unplaced = []
    ordered = sorted(problem.classes.values(), key=lambda item: (len(item.allowed_rooms) * len(item.allowed_timeslots), -item.enrollment, item.id))
    for item in ordered:
        candidates = [PlacementCandidate(item.id, room_id, slot_id) for slot_id in item.allowed_timeslots for room_id in item.allowed_rooms]
        rng.shuffle(candidates)
        feasible = []
        for candidate in candidates:
            trial = {**placements, item.id: candidate}
            if not check_hard_constraints(problem, trial):
                score = score_soft_constraints(problem, trial, config.weights).total
                feasible.append((score, candidate.timeslot_id, candidate.room_id, candidate))
        if feasible:
            placements[item.id] = min(feasible, key=lambda row: row[:3])[3]
        else:
            unplaced.append(UnplacedClass(item.id, item.course_code, "NO_HARD_FEASIBLE_PLACEMENT", "No allowed time-room pair satisfies all hard constraints."))
    score = score_soft_constraints(problem, placements, config.weights).total
    return GenerationResult("feasible" if not unplaced else "infeasible", placements, tuple(unplaced), score)

