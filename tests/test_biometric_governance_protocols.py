from pathlib import Path

DOCS = Path(__file__).parents[1] / "docs"


def read_protocol(name: str) -> str:
    text = (DOCS / name).read_text(encoding="utf-8")
    return " ".join(text.split())


def test_model_evaluation_protocol_requires_exact_artifact_and_written_approval() -> None:
    document = read_protocol("MODEL_EVALUATION.md")

    required_evidence = (
        "exact model/weights",
        "SHA-256",
        "complete licence text",
        "training-data provenance",
        "written commercial-use authorization",
        "NOT APPROVED",
        "No weights are downloaded or bundled",
    )
    for evidence in required_evidence:
        assert evidence in document, f"Model governance gate is missing: {evidence}"


def test_verification_protocol_prevents_identity_leakage_and_overclaiming() -> None:
    document = read_protocol("VERIFICATION_EVALUATION_PROTOCOL.md")

    required_controls = (
        "NOT APPROVED",
        "Keep identities mutually exclusive",
        "Keep captures and sessions belonging to one identity in the same partition",
        "Lock the final holdout partition",
        "identity-clustered method",
        "Do not interpret them as identity-level uncertainty",
        "recognition, embedding generation, liveness, capture upload",
    )
    for control in required_controls:
        assert control in document, f"Verification protocol is missing: {control}"


def test_presentation_attack_protocol_requires_class_specific_results_and_safe_fallback() -> None:
    document = read_protocol("PRESENTATION_ATTACK_EVALUATION_PROTOCOL.md")

    required_controls = (
        "NOT APPROVED",
        "printed-photo",
        "electronic displays",
        "APCER per tested presentation-attack instrument/class",
        "BPCER for bona fide presentations",
        "The risk owner must set class-specific acceptance criteria before holdout evaluation",
        "must fail closed",
        "non-biometric/manual fallback",
        "liveness and recognition remain disabled",
    )
    for control in required_controls:
        assert control in document, f"Presentation-attack protocol is missing: {control}"


def test_kiosk_acceptance_protocol_cannot_be_mistaken_for_device_approval() -> None:
    document = read_protocol("KIOSK_DEVICE_ACCEPTANCE.md")

    required_controls = (
        "no device has been accepted by this document",
        "does not authorize still-image capture",
        "Network inspection",
        "No biometric image retry queue",
        "Physical kiosk acceptance record reviewed and signed",
        "A **GO** decision requires every applicable check above to be PASS",
        "Those capabilities require a separate approved change",
    )
    for control in required_controls:
        assert control in document, f"Kiosk acceptance protocol is missing: {control}"
