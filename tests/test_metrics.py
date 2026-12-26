from fastapi.testclient import TestClient
from prometheus_client import REGISTRY

from app.main import app

client = TestClient(app)


def test_request_metrics():
    labels = {
        "method": "GET",
        "route": "/api",
        "status": "200",
    }

    before = REGISTRY.get_sample_value(
        "http_requests_total", labels
    ) or 0

    response = client.get("/api")
    assert response.status_code == 200

    after = REGISTRY.get_sample_value(
        "http_requests_total", labels
    )

    assert after == before + 1


def test_metrics_not_exposed_on_application_port():
    response = client.get("/metrics")
    assert response.status_code == 404
