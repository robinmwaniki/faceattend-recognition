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
    ],
)
def test_image_metadata_contract_rejects_unsupported_or_unbounded_input(payload) -> None:
    with pytest.raises(ValidationError):
        ImageQualityRequest.model_validate(payload)
