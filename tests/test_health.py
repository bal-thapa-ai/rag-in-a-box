from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint() -> None:
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200

    data = res.json()
    assert "status" in data
    assert "service" in data
    assert "version" in data
