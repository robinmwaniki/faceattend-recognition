import pytest
from pydantic import ValidationError

from app.contracts.recognition import ImageQualityRequest


def test_image_metadata_contract_accepts_bounded_supported_metadata() -> None:
    request = ImageQualityRequest(
        content_type="image/jpeg",
        content_length=1024,
        capture_id="capture-0001",
    )

    assert request.content_length == 1024


@pytest.mark.parametrize(
    "payload",
    [
        {
            "content_type": "image/gif",
            "content_length": 1024,
            "capture_id": "capture-0001",
        },
        {
            "content_type": "image/jpeg",
            "content_length": 0,
            "capture_id": "capture-0001",
        },
        {
            "content_type": "image/jpeg",
            "content_length": 5_000_001,
            "capture_id": "capture-0001",
        },
        {
            "content_type": "image/jpeg",
            "content_length": 1024,
            "capture_id": "capture-0001",
            "image_bytes": "must-not-be-accepted",
        },
        {
            "content_type": "image/jpeg",
            "content_length": "1024",
            "capture_id": "capture-0001",
        },
        {
            "content_type": "image/jpeg",
            "content_length": 1024.0,
            "capture_id": "capture-0001",
        },
        {
            "content_type": "image/jpeg",
            "content_length": True,
            "capture_id": "capture-0001",
        },
    ],
)
def test_image_metadata_contract_rejects_unsupported_or_unbounded_input(payload) -> None:
    with pytest.raises(ValidationError):
        ImageQualityRequest.model_validate(payload)


@pytest.mark.parametrize(
    "capture_id",
    [
        "short",
        " leading-identifier",
        "trailing-identifier ",
        "contains spaces",
        "contains/slash",
        "contains?query",
        "ümlaut-id-001",
        "x" * 129,
    ],
)
def test_capture_id_rejects_malformed_or_oversized_values(capture_id: str) -> None:
    with pytest.raises(ValidationError):
        ImageQualityRequest(
            content_type="image/png",
            content_length=512,
            capture_id=capture_id,
        )


def test_capture_id_accepts_safe_opaque_identifier_characters() -> None:
    request = ImageQualityRequest(
        content_type="image/png",
        content_length=512,
        capture_id="capture.v1:device_01",
    )

    assert request.capture_id == "capture.v1:device_01"
