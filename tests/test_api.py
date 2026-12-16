"""Integration tests against a real SQLite DB with Basic Auth.

Upstream had no automated tests. These exercise auth, CRUD, and persistence.
"""
import base64
import pytest

from app import create_app
from app.models import db as _db


def auth_header(user="miguel", pw="python"):
    token = base64.b64encode(f"{user}:{pw}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


@pytest.fixture()
def client(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}")
    with app.test_client() as c:
        yield c
    with app.app_context():
        _db.session.remove()
        _db.engine.dispose()


def test_requires_auth(client):
    assert client.get("/todo/api/v1.0/tasks").status_code == 403


def test_bad_credentials(client):
    assert client.get("/todo/api/v1.0/tasks", headers=auth_header(pw="wrong")).status_code == 403


def test_empty_list(client):
    r = client.get("/todo/api/v1.0/tasks", headers=auth_header())
    assert r.status_code == 200
    assert r.get_json()["tasks"] == []


def test_create_and_read(client):
    r = client.post(
        "/todo/api/v1.0/tasks",
        json={"title": "write tests", "description": "integration"},
        headers=auth_header(),
    )
    assert r.status_code == 201
    assert r.get_json()["task"]["title"] == "write tests"
    task_id = r.get_json()["task"]["id"]

    r = client.get(f"/todo/api/v1.0/tasks/{task_id}", headers=auth_header())
    assert r.status_code == 200
    assert r.get_json()["task"]["id"] == task_id


def test_create_requires_title(client):
    r = client.post("/todo/api/v1.0/tasks", json={"description": "no title"}, headers=auth_header())
    assert r.status_code == 400


def test_update(client):
    task_id = client.post(
        "/todo/api/v1.0/tasks", json={"title": "old"}, headers=auth_header()
    ).get_json()["task"]["id"]
    r = client.put(
        f"/todo/api/v1.0/tasks/{task_id}", json={"title": "new", "done": True},
        headers=auth_header(),
    )
    assert r.status_code == 200
    assert r.get_json()["task"]["title"] == "new"
    assert r.get_json()["task"]["done"] is True


def test_missing_returns_404(client):
    assert client.get("/todo/api/v1.0/tasks/999", headers=auth_header()).status_code == 404
    assert client.put("/todo/api/v1.0/tasks/999", json={"title": "x"}, headers=auth_header()).status_code == 404
    assert client.delete("/todo/api/v1.0/tasks/999", headers=auth_header()).status_code == 404


def test_delete(client):
    task_id = client.post(
        "/todo/api/v1.0/tasks", json={"title": "delete me"}, headers=auth_header()
    ).get_json()["task"]["id"]
    assert client.delete(f"/todo/api/v1.0/tasks/{task_id}", headers=auth_header()).status_code == 200
    assert client.get(f"/todo/api/v1.0/tasks/{task_id}", headers=auth_header()).status_code == 404
