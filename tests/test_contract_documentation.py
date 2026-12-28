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



def test_service_contract_documents_the_actual_correlation_id_format() -> None:
    from app.main import SAFE_CORRELATION_ID

    documentation = (
        Path(__file__).parents[1] / "docs" / "SERVICE_CONTRACT.md"
    ).read_text(encoding="utf-8")

    assert "bounded identifier" in documentation
    assert "letters, digits, dots, underscores, colons and hyphens" in documentation
    assert "canonical UUID" not in documentation
    assert SAFE_CORRELATION_ID.fullmatch("trace-123:segment_4")
    assert SAFE_CORRELATION_ID.fullmatch("invalid trace value") is None
    assert SAFE_CORRELATION_ID.fullmatch("x" * 129) is None
