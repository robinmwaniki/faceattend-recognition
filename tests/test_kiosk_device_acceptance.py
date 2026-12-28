from pathlib import Path

ACCEPTANCE_RECORD = (
    Path(__file__).parents[1] / "docs" / "KIOSK_DEVICE_ACCEPTANCE.md"
)


def test_kiosk_acceptance_record_is_preview_only_and_does_not_authorize_biometrics() -> None:
    documentation = ACCEPTANCE_RECORD.read_text(encoding="utf-8")

    assert "no device has been accepted" in documentation
    assert "preview-only workflow" in documentation
    assert "does not authorize still-image capture" in documentation
    assert "does not enable still capture" in documentation
    assert "attendance submission" in documentation


def test_acceptance_record_covers_permission_and_stream_lifecycle_failures() -> None:
    documentation = ACCEPTANCE_RECORD.read_text(encoding="utf-8")

    for required_check in (
        "Permission denied",
        "No camera device",
        "Camera disconnected during preview",
        "Operator stops preview",
        "View unmounts or becomes disabled",
        "Repeated start/stop",
        "Browser refresh / close",
    ):
        assert required_check in documentation


def test_acceptance_record_checks_privacy_and_network_boundaries() -> None:
    documentation = ACCEPTANCE_RECORD.read_text(encoding="utf-8")

    for required_check in (
        "Browser storage inspection",
        "Network inspection",
        "Console and telemetry inspection",
        "Offline / network interruption",
        "Unauthorized / unavailable API routes",
    ):
        assert required_check in documentation

    assert "no image or biometric payload" in documentation
    assert "No biometric image retry queue" in documentation


def test_acceptance_requires_approved_targets_and_all_governance_gates() -> None:
    documentation = ACCEPTANCE_RECORD.read_text(encoding="utf-8")

    for required_gate in (
        "commercial rights approved in writing",
        "Privacy/legal review completed",
        "Security review completed",
        "server-side byte-stream/decoded-image validation",
        "subgroup analysis and uncertainty",
        "Numeric device performance targets",
        "Physical kiosk acceptance record reviewed and signed",
    ):
        assert required_gate in documentation

    assert "[APPROVAL REQUIRED]" in documentation
    assert "A blank result is not a pass" in documentation


def test_acceptance_defaults_to_no_go_and_requires_evidence_per_device() -> None:
    documentation = ACCEPTANCE_RECORD.read_text(encoding="utf-8")

    assert "one record per exact kiosk hardware" in documentation
    assert "**Decision:** `[BLOCKED — default]`" in documentation
    assert "Any FAIL, BLOCKED, NOT TESTED or missing approval means **NO-GO**." in documentation
    assert "no face images or biometric data" in documentation
