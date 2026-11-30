"""Milestones 0 and 1: public health check and an (intentionally) unprotected /chat."""

from fastapi.testclient import TestClient


def test_health_is_public(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_chat_echoes_model_and_prompt(client: TestClient) -> None:
    resp = client.post("/chat", json={"model": "basic", "prompt": "what is RAG?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["model"] == "basic"
    assert "what is RAG?" in body["response"]


def test_chat_rejects_unknown_model(client: TestClient) -> None:
    resp = client.post("/chat", json={"model": "gpt-9", "prompt": "hi"})
    assert resp.status_code == 422


def test_premium_is_open_to_anyone_for_now(client: TestClient) -> None:
    # This is the PROBLEM we will fix in Milestones 4 and 7.
    # Expect this test to be changed then.
    resp = client.post("/chat", json={"model": "premium", "prompt": "hi"})
    assert resp.status_code == 200
