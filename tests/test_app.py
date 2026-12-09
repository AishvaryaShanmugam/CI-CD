import pytest
from app.main import app, TASKS


@pytest.fixture
def client():
    TASKS.clear()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_index(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "message" in r.get_json()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_add_and_list_task(client):
    r = client.post("/api/tasks", json={"title": "Learn CI/CD"})
    assert r.status_code == 201
    assert r.get_json()["title"] == "Learn CI/CD"
    r = client.get("/api/tasks")
    assert len(r.get_json()) == 1


def test_add_task_without_title_fails(client):
    r = client.post("/api/tasks", json={})
    assert r.status_code == 400
