from uuid import UUID, uuid4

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



def test_correlation_id_is_propagated_when_client_supplies_a_uuid() -> None:
    correlation_id = str(uuid4())

    response = client.get(
        "/health/live",
        headers={"X-Correlation-ID": correlation_id},
    )

    assert response.status_code == 200
    assert response.headers["x-correlation-id"] == correlation_id


def test_invalid_correlation_id_is_replaced_with_server_uuid() -> None:
    response = client.get(
        "/health/live",
        headers={"X-Correlation-ID": "invalid trace value"},
    )

    assert response.status_code == 200
    generated_id = response.headers["x-correlation-id"]
    assert str(UUID(generated_id)) == generated_id
    assert generated_id != "invalid trace value"
