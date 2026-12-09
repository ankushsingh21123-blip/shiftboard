import pytest
from app import create_app


@pytest.fixture
def c(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()


def add(c, person="Asha", day="Mon", start=9, end=13):
    return c.post("/api/shifts", json={"person": person, "day": day, "start": start, "end": end})


def test_health_and_page(c):
    assert c.get("/api/health").json["service"] == "shiftboard"
    assert b"ShiftBoard" in c.get("/").data


def test_add_shift(c):
    r = add(c)
    assert r.status_code == 201 and r.json["person"] == "asha" and r.json["day"] == "Mon"


def test_validation(c):
    assert add(c, person="").status_code == 400
    assert add(c, day="Funday").status_code == 400
    assert add(c, start=13, end=9).status_code == 400
    assert add(c, start=-1, end=4).status_code == 400
    assert add(c, start=9, end=25).status_code == 400


def test_overlap_rejected(c):
    assert add(c).status_code == 201
    assert add(c, start=12, end=16).status_code == 409
    assert add(c, start=8, end=10).status_code == 409


def test_back_to_back_allowed(c):
    assert add(c).status_code == 201
    assert add(c, start=13, end=17).status_code == 201


def test_other_person_and_day_allowed(c):
    assert add(c).status_code == 201
    assert add(c, person="Ravi").status_code == 201
    assert add(c, day="Tue").status_code == 201


def test_summary_and_delete(c):
    add(c, start=9, end=13)
    add(c, person="Ravi", start=9, end=17)
    d = c.get("/api/shifts").json
    monday = [s for s in d["summary"] if s["day"] == "Mon"][0]
    assert monday["shifts"] == 2 and monday["hours"] == 12 and monday["people"] == ["asha", "ravi"]
    sid = d["shifts"][0]["id"]
    assert c.delete(f"/api/shifts/{sid}").status_code == 200
    assert c.delete(f"/api/shifts/{sid}").status_code == 404
