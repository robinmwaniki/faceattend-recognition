from uuid import UUID

import pytest
from pydantic import ValidationError

from app.contracts.attendance_outcome import RecognitionOutcome


BASE = {
    "contract_version": "1",
    "request_id": "f90e3c62-5cc4-4e36-99a9-6f62efad79c2",
    "challenge_id": "7e98d6a4-fd56-45dc-b9ec-11e4d74a9a15",
    "employee_reference": "4b2f59e6-83bd-4a65-b7d4-27f7c83b78b4",
    "match_outcome": "MATCH",
    "quality_outcome": "PASS",
    "presentation_attack_outcome": "PASS",
    "model_version": "approved-model-1",
    "issued_at": "2026-12-20T15:00:00Z",
    "expires_at": "2026-12-20T15:00:20Z",
}


def test_recognition_outcome_accepts_only_bounded_safe_metadata() -> None:
    outcome = RecognitionOutcome.model_validate(BASE)

    assert outcome.request_id == UUID(BASE["request_id"])
    assert outcome.match_outcome == "MATCH"
    assert outcome.model_version == "approved-model-1"
    assert (
        outcome.model_dump(mode="json", by_alias=True)["employeeReference"]
        == "4b2f59e6-83bd-4a65-b7d4-27f7c83b78b4"
    )
    assert outcome.model_dump(by_alias=True)["contractVersion"] == "1"


@pytest.mark.parametrize(
    "updates",
    [
        {"match_outcome": "MATCH", "quality_outcome": "FAIL"},
        {"match_outcome": "MATCH", "presentation_attack_outcome": "FAIL"},
        {"match_outcome": "MATCH", "model_version": None},
        {"match_outcome": "UNAVAILABLE"},
        {"employee_reference": "short"},
        {"employee_reference": "employee with spaces"},
        {"model_version": "x" * 65},
        {"expires_at": "2026-12-20T15:02:00Z"},
        {"issued_at": "2026-12-20T15:00:00+03:00"},
        {"face_embedding": [0.1, 0.2]},
        {"similarity_score": 0.99},
        {"image_bytes": "not-allowed"},
    ],
)
def test_recognition_outcome_rejects_unsafe_or_inconsistent_values(updates) -> None:
    with pytest.raises(ValidationError):
        RecognitionOutcome.model_validate({**BASE, **updates})


def test_unavailable_service_result_is_explicit_and_non_approving() -> None:
    outcome = RecognitionOutcome.model_validate(
        {
            **BASE,
            "match_outcome": "UNAVAILABLE",
            "quality_outcome": "UNAVAILABLE",
            "presentation_attack_outcome": "UNAVAILABLE",
            "model_version": None,
        }
    )

    assert outcome.match_outcome == "UNAVAILABLE"


@pytest.mark.parametrize(
    "forbidden_field",
    [
        "email",
        "phone",
        "notification_provider",
        "notification_message",
        "smtp_credentials",
        "kiosk_credentials",
        "attendance_timestamp",
        "face_image",
        "embedding",
        "biometric_template",
        "recognition_score",
    ],
)
def test_recognition_outcome_rejects_notification_credentials_and_biometric_fields(
    forbidden_field: str,
) -> None:
    with pytest.raises(ValidationError):
        RecognitionOutcome.model_validate({**BASE, forbidden_field: "must-not-cross-boundary"})


def test_recognition_outcome_is_immutable_after_validation() -> None:
    outcome = RecognitionOutcome.model_validate(BASE)

    with pytest.raises(ValidationError):
        outcome.match_outcome = "NO_MATCH"
