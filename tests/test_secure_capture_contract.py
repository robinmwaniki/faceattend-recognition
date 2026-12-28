from pathlib import Path

CAPTURE_CONTRACT = Path(__file__).parents[1] / "docs" / "SECURE_CAPTURE_CONTRACT.md"


def test_capture_contract_remains_design_only_until_approval() -> None:
    documentation = " ".join(CAPTURE_CONTRACT.read_text(encoding="utf-8").split())

    assert "Design contract only" in documentation
    assert "No image-upload, quality-assessment or recognition endpoint is enabled" in documentation
    assert "Do not accept image payloads until the model, licence" in documentation
    assert "recognition service remains disabled" in documentation
    assert "attendance is unavailable" in documentation


def test_capture_contract_requires_explicit_permission_and_media_cleanup() -> None:
    documentation = " ".join(CAPTURE_CONTRACT.read_text(encoding="utf-8").split())

    assert "only after an explicit user action" in documentation
    assert "Stop every media track immediately after capture" in documentation
    assert "on cancellation" in documentation
    assert "on component unmount" in documentation
    assert "Clear references and temporary buffers on success and failure" in documentation


def test_capture_contract_prohibits_biometric_persistence_and_offline_retries() -> None:
    documentation = " ".join(CAPTURE_CONTRACT.read_text(encoding="utf-8").split())

    assert "transient memory only" in documentation
    assert "local storage, session storage, IndexedDB" in documentation
    assert "Do not queue biometric images for offline retries" in documentation
    assert "Do not retain images or embeddings for debugging" in documentation


def test_metadata_contract_is_not_mistaken_for_image_upload_validation() -> None:
    documentation = " ".join(CAPTURE_CONTRACT.read_text(encoding="utf-8").split())

    assert "accepts metadata only" in documentation
    assert "not an upload endpoint" in documentation
    assert "do not validate an actual HTTP body" in documentation
    assert "decoded image format, dimensions, pixel count or decompression cost" in documentation
    assert "independently validate the actual content type" in documentation


def test_capture_contract_preserves_signed_challenge_and_backend_authority() -> None:
    documentation = " ".join(CAPTURE_CONTRACT.read_text(encoding="utf-8").split())

    assert "signed by the backend" in documentation
    assert "reject `none` and algorithm substitution" in documentation
    assert (
        "backend verifies the signature using a pinned recognition-service public key"
        in documentation
    )
    assert "remains authoritative for attendance state" in documentation
    assert "never authenticates as a kiosk" in documentation


def test_capture_contract_keeps_capture_and_recognition_routes_unavailable() -> None:
    documentation = " ".join(CAPTURE_CONTRACT.read_text(encoding="utf-8").split())

    for route in (
        "POST /v1/capture",
        "POST /v1/recognize",
        "POST /v1/embeddings",
        "POST /v1/liveness",
    ):
        assert route in documentation
    assert "remain unavailable" in documentation
