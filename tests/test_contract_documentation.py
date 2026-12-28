from pathlib import Path

from app.contracts.attendance_outcome import RecognitionOutcome

CONTRACT_DOCUMENT = Path(__file__).parents[1] / "docs" / "ATTENDANCE_OUTCOME_CONTRACT.md"


def test_documented_outcome_fields_stay_in_sync_with_runtime_schema() -> None:
    documentation = CONTRACT_DOCUMENT.read_text(encoding="utf-8")
    schema_fields = set(RecognitionOutcome.model_json_schema(by_alias=True)["properties"])

    assert schema_fields == {
        "contractVersion",
        "requestId",
        "challengeId",
        "employeeReference",
        "match",
        "quality",
        "liveness",
        "modelVersion",
        "issuedAt",
        "expiresAt",
    }
    for field in schema_fields:
        assert field in documentation, f"Outcome field {field} is missing from the contract guide"


def test_contract_guide_preserves_authoritative_backend_and_privacy_boundaries() -> None:
    documentation = CONTRACT_DOCUMENT.read_text(encoding="utf-8").replace("**", "")

    required_boundary_statements = (
        "not attendance authorization",
        "backend independently authenticates",
        "alone creates the attendance event",
        "face images",
        "embeddings",
        "similarity/confidence scores",
        "does not call the backend, write attendance",
    )
    for statement in required_boundary_statements:
        assert statement in documentation
