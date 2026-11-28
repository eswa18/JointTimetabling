def prepare(client):
    dataset = client.post("/api/datasets/sample/load").json()
    return client.post("/api/schedules/generate", json={"dataset_id": dataset["id"], "seed": 42}).json()


def test_invalid_what_if_is_not_committed(client):
    generated = prepare(client)
    before = client.get("/api/versions").json()["total"]
    response = client.post(
        f"/api/schedules/{generated['version_id']}/what-if",
        json={"class_id": 1, "timeslot_id": 1, "room_id": 1},
    )
    assert response.status_code == 200
    assert response.json()["can_apply"] is False
    assert response.json()["hard_violations"]
    assert client.get("/api/versions").json()["total"] == before


def test_what_if_checks_faculty_and_student_collisions(client):
    generated = prepare(client)
    version_id = generated["version_id"]
    faculty_collision = client.post(
        f"/api/schedules/{version_id}/what-if",
        json={"class_id": 6, "timeslot_id": 1, "room_id": 1},
    ).json()
    assert "FACULTY_COLLISION" in {item["code"] for item in faculty_collision["hard_violations"]}

    student_collision = client.post(
        f"/api/schedules/{version_id}/what-if",
        json={"class_id": 3, "timeslot_id": 1, "room_id": 1},
    ).json()
    assert "STUDENT_COLLISION" in {item["code"] for item in student_collision["hard_violations"]}


def test_complete_sample_to_repair_flow(client):
    generated = prepare(client)
    version_id = generated["version_id"]
    conflicts = client.get(f"/api/schedules/{version_id}/conflicts").json()
    assert conflicts["items"]
    suggestions = client.post(
        f"/api/schedules/{version_id}/repairs",
        json={"conflict_id": conflicts["items"][0]["id"], "limit": 3},
    ).json()
    assert suggestions["items"]
    repair_id = suggestions["items"][0]["id"]
    applied = client.post(f"/api/schedules/{version_id}/repairs/{repair_id}/apply")
    assert applied.status_code == 201
    assert applied.json()["hard_violations"] == 0
    assert applied.json()["parent_version_id"] == version_id
    repaired = client.get(f"/api/schedules/{applied.json()['version_id']}").json()
    occupied = [(item["room_id"], item["timeslot_id"]) for item in repaired["placements"]]
    assert len(occupied) == len(set(occupied))
    assert repaired["metrics"]["fairness"]["by_cohort"]["CSE-4"] == 0


def test_restore_creates_a_new_version(client):
    generated = prepare(client)
    restored = client.post(f"/api/versions/{generated['version_id']}/restore")
    assert restored.status_code == 201
    assert restored.json()["parent_version_id"] == generated["version_id"]
    assert client.get("/api/versions").json()["total"] == 2
