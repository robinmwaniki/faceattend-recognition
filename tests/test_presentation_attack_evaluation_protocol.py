from pathlib import Path

PROTOCOL_DOCUMENT = (
    Path(__file__).parents[1] / "docs" / "PRESENTATION_ATTACK_EVALUATION_PROTOCOL.md"
)


def test_presentation_attack_protocol_requires_pre_registered_test_matrix() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "**NOT APPROVED" in documentation
    assert "Pre-registered test matrix" in documentation
    assert "printed-photo presentation" in documentation
    assert "electronic displays" in documentation
    assert "low-quality input" in documentation


def test_presentation_attack_protocol_prevents_subject_and_session_leakage() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "disjoint development" in documentation
    assert "Keep all captures from one subject and session in a single partition" in documentation
    assert "Pre-register the operating point before opening holdout results" in documentation


def test_presentation_attack_protocol_requires_class_specific_reporting() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "APCER per tested presentation-attack instrument/class" in documentation
    assert "BPCER" in documentation
    assert "Do not pool materially different attack classes" in documentation
    assert "account for clustering" in documentation


def test_presentation_attack_protocol_keeps_runtime_disabled_until_approval() -> None:
    documentation = " ".join(PROTOCOL_DOCUMENT.read_text(encoding="utf-8").split())

    assert "no recognition assertion" in documentation
    assert "non-biometric/manual fallback" in documentation
    assert "liveness and recognition remain disabled" in documentation
    assert "employee biometric processing remain unavailable" in documentation
