import pytest

from app import create_app, db
from app.models import User, JournalEntry


@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "test-secret",
    })

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()


def test_signup_and_login_flow(client):
    response = client.post(
        "/signup",
        json={"username": "alice", "password": "secret123", "email": "alice@example.com"},
    )
    assert response.status_code == 201
    assert response.get_json()["user"]["username"] == "alice"

    login_response = client.post(
        "/login",
        json={"username": "alice", "password": "secret123"},
    )
    assert login_response.status_code == 200

    me_response = client.get("/me")
    assert me_response.status_code == 200
    assert me_response.get_json()["username"] == "alice"


def test_entries_are_user_scoped_and_paginated(client):
    client.post(
        "/signup",
        json={"username": "alice", "password": "secret123", "email": "alice@example.com"},
    )
    client.post(
        "/signup",
        json={"username": "bob", "password": "secret456", "email": "bob@example.com"},
    )

    client.post(
        "/login",
        json={"username": "alice", "password": "secret123"},
    )

    for index in range(3):
        response = client.post(
            "/entries",
            json={
                "title": f"Entry {index}",
                "content": f"Content {index}",
                "mood": "calm",
                "category": "reflection",
            },
        )
        assert response.status_code == 201

    list_response = client.get("/entries?page=1&per_page=2")
    assert list_response.status_code == 200
    payload = list_response.get_json()
    assert payload["page"] == 1
    assert payload["per_page"] == 2
    assert payload["total"] == 3
    assert len(payload["items"]) == 2

    client.post("/logout")
    client.post(
        "/login",
        json={"username": "bob", "password": "secret456"},
    )

    unauthorized_response = client.get("/entries/1")
    assert unauthorized_response.status_code == 404
