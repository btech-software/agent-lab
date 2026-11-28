import pytest
from fastapi.testclient import TestClient

from agent_lab.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_liveness_check(client):
    response = client.get("/status/liveness")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_check(client):
    response = client.get("/status/readiness")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metrics(client):
    response = client.get("/status/metrics")
    assert response.status_code == 200, "The /metrics endpoint should return 200"
    data = response.json()

    assert "application" in data, "The response should contain the 'application' key"
    assert "uptime_seconds" in data["application"], "It should contain 'uptime_seconds'"
    assert "startup_time" in data["application"], "It should contain 'startup_time'"

    assert "system" in data, "The response should contain the 'system' key"
    assert "cpu_usage_percent" in data["system"], (
        "It should contain 'cpu_usage_percent'"
    )
    assert "memory" in data["system"], "It should contain memory information"
    assert "disk" in data["system"], "It should contain disk information"

    assert "threads" in data, "The response should contain the 'threads' key"
    assert "active_count" in data["threads"], "It should contain 'active_count'"
