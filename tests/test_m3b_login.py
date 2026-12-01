"""Milestone 3b: login issues a JWT."""

from fastapi.testclient import TestClient

from app.security import decode_access_token

ALICE = {"username": "alice", "password": "password123"}


def _register(client: TestClient) -> int:
    return client.post("/auth/register", json=ALICE).json()["id"]


def test_login_returns_bearer_token_for_user_id(client: TestClient) -> None:
    user_id = _register(client)
    resp = client.post("/auth/token", data=ALICE)  # form data, not JSON
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    claims = decode_access_token(body["access_token"])
    assert claims is not None
    assert claims["sub"] == str(user_id)


def test_wrong_password_is_401_with_bearer_challenge(client: TestClient) -> None:
    _register(client)
    resp = client.post("/auth/token", data={"username": "alice", "password": "nope-nope"})
    assert resp.status_code == 401
    assert resp.headers["www-authenticate"] == "Bearer"


def test_unknown_user_and_wrong_password_look_identical(client: TestClient) -> None:
    # No user enumeration: same status and same message.
    _register(client)
    wrong_pw = client.post("/auth/token", data={"username": "alice", "password": "nope-nope"})
    no_user = client.post("/auth/token", data={"username": "nobody", "password": "nope-nope"})
    assert wrong_pw.status_code == no_user.status_code == 401
    assert wrong_pw.json() == no_user.json()


def test_login_expects_form_not_json(client: TestClient) -> None:
    _register(client)
    resp = client.post("/auth/token", json=ALICE)
    assert resp.status_code == 422
