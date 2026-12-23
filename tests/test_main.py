from fastapi.testclient import TestClient

from app.main import app, ENVIRONMENT, VERSION

client = TestClient(app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Payments Service" in response.text
    assert "Fouad's Platform" in response.text
    assert f"v{VERSION}" in response.text
    assert "{{VERSION}}" not in response.text
    assert "{{ENVIRONMENT}}" not in response.text


def test_service_info():
    response = client.get("/api")

    assert response.status_code == 200
    assert response.json() == {
        "service": "payments-api",
        "version": VERSION,
        "environment": ENVIRONMENT,
    }


def test_health():
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_readiness():
    response = client.get("/readyz")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_openapi_version():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["version"] == VERSION


def test_release_info():
    response = client.get("/api/release")

    assert response.status_code == 200
    assert response.json() == {
        "service": "payments-api",
        "version": VERSION,
        "environment": ENVIRONMENT,
        "release": "progressive-delivery",
    }
