from app.services.constraints import Violation
from app.services.evaluator import explain_conflict


def test_student_overlap_explanation_names_impact_and_action():
    violation = Violation(
        code="STUDENT_COLLISION",
        severity="hard",
        affected_entities=("CS301", "MA204"),
        rule="A student cannot attend two allocated classes at the same time.",
        explanation="18 students have CS301 and MA204 on Monday at 10:00.",
        affected_count=18,
    )
    result = explain_conflict(None, violation)
    assert result.title == "Student timetable overlap"
    assert result.rule == violation.rule
    assert result.affected_count == 18
    assert "Monday at 10:00" in result.summary
    assert result.possible_actions


def test_unknown_student_uses_standard_not_found_envelope(client):
    dataset = client.post("/api/datasets/sample/load").json()
    version = client.post("/api/schedules/generate", json={"dataset_id": dataset["id"], "seed": 42}).json()["version_id"]
    response = client.get(f"/api/students/UNKNOWN/schedule?version={version}")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"

