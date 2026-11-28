from app.services.constraints import PlacementCandidate, Problem, Room, ScheduledClass, Timeslot
from app.services.scheduler import GenerationConfig, generate_schedule


def sample_problem():
    return Problem(
        rooms={1: Room(1, "R1", 50), 2: Room(2, "R2", 30)},
        timeslots={1: Timeslot(1, "Monday", "09:00", "10:00"), 2: Timeslot(2, "Tuesday", "10:00", "11:00")},
        classes={
            1: ScheduledClass(1, "CS301", "A", 40, 1, (1, 2), (1, 2), (1, 2)),
            2: ScheduledClass(2, "MA204", "A", 25, 2, (1, 2), (1, 2), (1, 3)),
        },
    )


def test_same_seed_replays_identically():
    config = GenerationConfig(seed=42)
    left = generate_schedule(sample_problem(), config)
    right = generate_schedule(sample_problem(), config)
    assert left.placements == right.placements
    assert left.unplaced == right.unplaced


def test_impossible_problem_reports_unplaced_class():
    problem = Problem(
        rooms={1: Room(1, "Tiny", 10)},
        timeslots={1: Timeslot(1, "Monday", "09:00", "10:00")},
        classes={1: ScheduledClass(1, "CS999", "A", 80, 1, (1,), (1,), (1,))},
    )
    result = generate_schedule(problem, GenerationConfig(seed=7))
    assert result.status == "infeasible"
    assert result.unplaced[0].reason_code == "NO_HARD_FEASIBLE_PLACEMENT"


def test_generation_api_is_deterministic_and_feasible(client):
    dataset = client.post("/api/datasets/sample/load").json()
    payload = {"dataset_id": dataset["id"], "seed": 42, "weights": {"late_classes": 2, "room_fit": 1}}
    left = client.post("/api/schedules/generate", json=payload).json()
    right = client.post("/api/schedules/generate", json=payload).json()
    assert left["placements"] == right["placements"]
    assert left["metrics"]["hard_violations"] == 0

