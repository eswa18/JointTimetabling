from app.services.importer import parse_itc_xml


MINIMAL_VALID_XML = b"""
<problem name="mini">
  <rooms><room id="R1" capacity="40" /></rooms>
  <courses><course id="CS301" name="Algorithms" /></courses>
  <classes><class id="C1" course="CS301" enrollment="35" faculty="F1" rooms="R1" times="MON-09" /></classes>
</problem>
"""


def test_parse_minimal_itc_fixture():
    parsed = parse_itc_xml(MINIMAL_VALID_XML)
    assert parsed.name == "mini"
    assert parsed.rooms[0].capacity == 40
    assert parsed.classes[0].course_code == "CS301"


def test_invalid_import_does_not_replace_active_dataset(client):
    original = client.post("/api/datasets/sample/load").json()["id"]
    response = client.post(
        "/api/datasets/import",
        files={"file": ("broken.xml", b"<problem><rooms>", "application/xml")},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_XML"
    assert client.get("/api/datasets/active").json()["id"] == original


def test_reimporting_same_valid_xml_creates_a_new_active_dataset(client):
    first = client.post("/api/datasets/import", files={"file": ("mini.xml", MINIMAL_VALID_XML, "application/xml")})
    second = client.post("/api/datasets/import", files={"file": ("mini.xml", MINIMAL_VALID_XML, "application/xml")})
    assert first.status_code == 201
    assert second.status_code == 201
    assert second.json()["id"] != first.json()["id"]
    assert client.get("/api/datasets/active").json()["id"] == second.json()["id"]
