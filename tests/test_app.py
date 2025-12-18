from fastapi.testclient import TestClient

from app.main import build_app


client = TestClient(build_app())


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_run_with_context():
    payload = {
        "prompt": "Summarize the refund policy",
        "context": ["Refunds are processed within 5 days after approval."],
        "expected_entities": ["refunds", "approval"],
    }
    resp = client.post("/v1/run", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["text"]
    assert len(body["guardrails"]) == 2
    assert "coverage" in body["scores"]
