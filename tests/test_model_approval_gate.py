from pathlib import Path

MODEL_EVALUATION_DOCUMENT = Path(__file__).parents[1] / "docs" / "MODEL_EVALUATION.md"


def test_model_approval_document_keeps_recognition_fail_closed() -> None:
    documentation = MODEL_EVALUATION_DOCUMENT.read_text(encoding="utf-8")

    assert "**Status: no model selected.**" in documentation
    assert "**NOT APPROVED — no candidate evidence recorded**" in documentation
    assert "**Current decision remains: NOT APPROVED.**" in documentation
    assert "No weights are downloaded or bundled" in documentation
    assert "no inference endpoint is enabled" in documentation


def test_model_approval_requires_exact_artifact_and_independent_reviews() -> None:
    documentation = MODEL_EVALUATION_DOCUMENT.read_text(encoding="utf-8")

    required_gate_evidence = (
        "exact model/weights",
        "SHA-256",
        "complete licence text",
        "training-data provenance",
        "evaluation results",
        "deployment target",
        "risk owner",
        "approval date",
        "technical, security and privacy/legal owners",
    )
    for evidence in required_gate_evidence:
        assert evidence in documentation, (
            f"Model approval gate is missing required evidence: {evidence}"
        )


def test_research_candidates_are_not_mistaken_for_approved_models() -> None:
    documentation = MODEL_EVALUATION_DOCUMENT.read_text(encoding="utf-8")

    assert "**Not cleared for commercial use.**" in documentation
    assert "**Disposition: NOT APPROVED; do not download or integrate yet.**" in documentation
    assert "This screening does not change the decision record" in documentation
