"""Milestone 2c: registration."""

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.models import User

ALICE = {"username": "alice", "password": "password123"}


def test_register_returns_201_without_secrets(client: TestClient) -> None:
    resp = client.post("/auth/register", json=ALICE)
    assert resp.status_code == 201
    body = resp.json()
    assert body["username"] == "alice"
    assert body["role"] == "user"
    assert body["tier"] == "basic"
    assert "password" not in body
    assert "password_hash" not in body


def test_password_is_stored_hashed(client: TestClient, session: Session) -> None:
    client.post("/auth/register", json=ALICE)
    user = session.exec(select(User).where(User.username == "alice")).one()
    assert user.password_hash != "password123"
    assert user.password_hash.startswith("$argon2id$")


def test_duplicate_username_is_409(client: TestClient) -> None:
    client.post("/auth/register", json=ALICE)
    resp = client.post("/auth/register", json=ALICE)
    assert resp.status_code == 409


def test_short_password_is_422(client: TestClient) -> None:
    resp = client.post("/auth/register", json={"username": "bob", "password": "short"})
    assert resp.status_code == 422


def test_client_cannot_make_itself_admin(client: TestClient) -> None:
    # Mass assignment: extra fields must be ignored.
    payload = {**ALICE, "role": "admin", "tier": "premium"}
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 201
    assert resp.json()["role"] == "user"
    assert resp.json()["tier"] == "basic"
