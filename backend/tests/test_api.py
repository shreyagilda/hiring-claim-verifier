"""API-level tests. The verification pipeline and database are stubbed,
so these run offline and need no API keys."""
from fastapi.testclient import TestClient

from app import main
from app.models import Status, Verdict

client = TestClient(main.app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_verify_returns_verdict(monkeypatch):
    fake = Verdict(status=Status.NEEDS_REVIEW, reasons=["No usable evidence found."])
    monkeypatch.setattr(main, "verify", lambda claim: fake)
    monkeypatch.setattr(main.db, "save", lambda claim, verdict: 1)

    r = client.post("/verify", json={"company": "Alpha", "role": "SAP Consultant"})

    assert r.status_code == 200
    assert r.json()["status"] == "needs_review"


def test_verify_rejects_incomplete_claim():
    r = client.post("/verify", json={"company": "Alpha"})
    assert r.status_code == 422


def test_eval_endpoint_shape():
    body = client.get("/eval").json()
    assert {"current", "curve"} <= body.keys()
    assert len(body["curve"]) == 6
    assert 0.0 <= body["current"]["accuracy"] <= 1.0
    assert "false_supported_rate" in body["current"]
