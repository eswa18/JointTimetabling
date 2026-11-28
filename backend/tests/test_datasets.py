def test_load_sample_creates_expected_records(client):
    response = client.post("/api/datasets/sample/load")
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "KL University Demonstration Dataset"
    assert body["counts"] == {
        "courses": 6,
        "classes": 12,
        "rooms": 4,
        "faculty": 5,
        "students": 24,
        "requests": 96,
    }


def test_loading_sample_twice_replaces_instead_of_duplicates(client):
    first = client.post("/api/datasets/sample/load").json()
    second = client.post("/api/datasets/sample/load").json()
    assert first["id"] != second["id"]
    assert second["counts"]["students"] == 24
    assert client.get("/api/datasets/active").json()["id"] == second["id"]

