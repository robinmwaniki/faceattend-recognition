from pathlib import Path

PROTOCOL_DOCUMENT = Path(__file__).parents[1] / "docs" / "VERIFICATION_EVALUATION_PROTOCOL.md"


def test_verification_protocol_requires_identity_disjoint_partitions() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "mutually exclusive across enrollment/reference" in documentation
    assert "development/calibration" in documentation
    assert "final holdout test partitions" in documentation
    assert (
        "Keep captures and sessions belonging to one identity in the same partition"
        in documentation
    )
    assert "evaluate it once" in documentation


def test_verification_protocol_separates_calibration_from_holdout() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "select candidate thresholds using development" in documentation
    assert "before inspecting holdout results" in documentation
    assert "requires a new untouched holdout" in documentation


def test_verification_protocol_documents_clustered_observation_limits() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "correlated comparisons from repeated identities" in documentation
    assert "identity-clustered method" in documentation
    assert "Do not report a zero observed error rate as zero risk" in documentation


def test_verification_protocol_remains_blocked_pending_approval() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "**NOT APPROVED" in documentation
    assert "do not collect or process employee biometric data" in documentation
    assert "remain disabled" in documentation
