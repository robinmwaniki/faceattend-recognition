from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_liveness_endpoint_returns_alive() -> None:
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"
    assert response.headers.get("x-correlation-id")


def test_readiness_reports_recognition_disabled_until_approved() -> None:
    response = client.get("/health/ready")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ready"
    assert payload["recognition"]["enabled"] is False
    assert payload["recognition"]["state"] == "disabled_pending_model_approval"


def test_unknown_routes_return_not_found() -> None:
    response = client.get("/v1/recognize")

    assert response.status_code == 404
