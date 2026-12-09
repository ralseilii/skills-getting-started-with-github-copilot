import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    original = {name: dict(details, participants=list(details["participants"])) for name, details in activities.items()}
    yield
    activities.clear()
    activities.update(original)


def test_get_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Programming Class" in data


def test_signup_success():
    response = client.post("/activities/Chess Club/signup", params={"email": "newstudent@mergington.edu"})
    assert response.status_code == 200
    assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_duplicate_rejected():
    response = client.post("/activities/Chess Club/signup", params={"email": "michael@mergington.edu"})
    assert response.status_code == 400


def test_signup_activity_not_found():
    response = client.post("/activities/Unknown Club/signup", params={"email": "a@mergington.edu"})
    assert response.status_code == 404


def test_signup_invalid_email():
    response = client.post("/activities/Chess Club/signup", params={"email": "not-an-email"})
    assert response.status_code == 400


def test_unregister_success():
    response = client.delete("/activities/Chess Club/unregister", params={"email": "michael@mergington.edu"})
    assert response.status_code == 200
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]


def test_unregister_not_signed_up():
    response = client.delete("/activities/Chess Club/unregister", params={"email": "ghost@mergington.edu"})
    assert response.status_code == 404
