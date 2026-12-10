import pytest
from app.main import app, ORDERS


@pytest.fixture
def client():
    ORDERS.clear()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_index(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "message" in r.get_json()


def test_index_page_for_browsers(client):
    r = client.get("/", headers={"Accept": "text/html"})
    assert r.status_code == 200
    assert b"Spice Garden" in r.data


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_menu_has_dishes(client):
    r = client.get("/api/menu")
    assert r.status_code == 200
    assert len(r.get_json()) >= 5


def test_place_order_and_list(client):
    r = client.post("/api/orders", json={"items": [{"id": 1, "qty": 2}, {"id": 7, "qty": 1}]})
    assert r.status_code == 201
    assert r.get_json()["total"] == 80 * 2 + 40
    r = client.get("/api/orders")
    assert len(r.get_json()) == 1


def test_empty_order_fails(client):
    r = client.post("/api/orders", json={"items": []})
    assert r.status_code == 400


def test_unknown_dish_fails(client):
    r = client.post("/api/orders", json={"items": [{"id": 999, "qty": 1}]})
    assert r.status_code == 400


def test_bad_quantity_fails(client):
    r = client.post("/api/orders", json={"items": [{"id": 1, "qty": 50}]})
    assert r.status_code == 400
