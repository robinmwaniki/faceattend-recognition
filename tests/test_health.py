import asyncio
import json
import logging
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request
from starlette.responses import Response

from app.main import (
    StructuredJsonFormatter,
    app,
    correlation_id_context,
    correlation_id_middleware,
    unexpected_error_handler,
)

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


def test_safe_non_uuid_correlation_id_is_propagated_unchanged() -> None:
    correlation_id = "trace-123:segment_4"

    response = client.get(
        "/health/live",
        headers={"X-Correlation-ID": correlation_id},
    )

    assert response.status_code == 200
    assert response.headers["x-correlation-id"] == correlation_id


def test_structured_log_contains_correlation_context_without_payload_fields() -> None:
    correlation_id = "trace-123:segment_4"
    token = correlation_id_context.set(correlation_id)
    try:
        record = logging.LogRecord(
            "faceattend.recognition",
            logging.INFO,
            __file__,
            1,
            "service_probe_completed",
            (),
            None,
        )
        payload = json.loads(StructuredJsonFormatter().format(record))
    finally:
        correlation_id_context.reset(token)

    assert payload["correlation_id"] == correlation_id
    assert payload["message"] == "service_probe_completed"
    assert payload["level"] == "INFO"
    assert "password" not in payload
    assert "recognitionAssertion" not in payload


def test_unhandled_error_does_not_expose_exception_content(caplog) -> None:
    sensitive_detail = "biometric-frame-bytes-and-private-token"
    request = Request(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/internal/test",
            "raw_path": b"/internal/test",
            "query_string": b"",
            "headers": [],
            "server": ("test", 443),
            "client": ("test", 123),
        }
    )

    async def invoke():
        return await unexpected_error_handler(
            request,
            RuntimeError(sensitive_detail),
        )

    with caplog.at_level(logging.ERROR, logger="faceattend.recognition"):
        response = asyncio.run(invoke())

    assert response.status_code == 500
    assert sensitive_detail.encode() not in response.body
    assert len(caplog.records) == 1
    assert caplog.records[0].getMessage() == "unhandled_service_error type=RuntimeError"
    assert sensitive_detail not in caplog.text


def test_correlation_context_is_reset_after_request_exception() -> None:
    correlation_id = "trace-123:segment_4"
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/health/live",
        "raw_path": b"/health/live",
        "query_string": b"",
        "headers": [(b"x-correlation-id", correlation_id.encode())],
        "server": ("test", 80),
        "client": ("test", 123),
    }
    request = Request(scope)

    async def fail(_request: Request) -> Response:
        assert correlation_id_context.get() == correlation_id
        raise RuntimeError("synthetic failure")

    async def invoke() -> None:
        try:
            await correlation_id_middleware(request, fail)
        except RuntimeError as error:
            assert str(error) == "synthetic failure"
        else:
            raise AssertionError("Expected middleware to propagate the failure")
        assert correlation_id_context.get() is None

    asyncio.run(invoke())


@pytest.mark.parametrize(
    "method",
    ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"],
)
@pytest.mark.parametrize(
    "path",
    [
        "/v1/capture",
        "/v1/recognize",
        "/v1/embeddings",
        "/v1/liveness",
    ],
)
def test_biometric_processing_routes_are_not_exposed(method: str, path: str) -> None:
    response = client.request(method, path, json={"image": "must-not-be-accepted"})

    assert response.status_code == 404
    assert "image" not in response.text
