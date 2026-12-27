import math

import pytest

from app.evaluation.metrics import VerificationSample, evaluate_threshold


def test_evaluate_threshold_calculates_false_accept_and_reject_rates() -> None:
    samples = [
        VerificationSample(is_genuine=True, score=0.91),
        VerificationSample(is_genuine=True, score=0.72),
        VerificationSample(is_genuine=False, score=0.81),
        VerificationSample(is_genuine=False, score=0.22),
    ]

    result = evaluate_threshold(samples, threshold=0.8)

    assert result.genuine_count == 2
    assert result.impostor_count == 2
    assert result.true_accepts == 1
    assert result.false_rejects == 1
    assert result.false_accepts == 1
    assert result.true_rejects == 1
    assert result.false_accept_rate == 0.5
    assert result.false_reject_rate == 0.5


def test_score_equal_to_threshold_is_accepted() -> None:
    result = evaluate_threshold(
        [
            VerificationSample(is_genuine=True, score=0.5),
            VerificationSample(is_genuine=False, score=0.5),
        ],
        threshold=0.5,
    )

    assert result.true_accepts == 1
    assert result.false_accepts == 1


@pytest.mark.parametrize("threshold", [math.nan, math.inf, -math.inf, True, "0.5"])
def test_rejects_invalid_threshold(threshold) -> None:
    with pytest.raises(ValueError, match="threshold"):
        evaluate_threshold(
            [
                VerificationSample(is_genuine=True, score=0.8),
                VerificationSample(is_genuine=False, score=0.2),
            ],
            threshold=threshold,
        )


@pytest.mark.parametrize(
    "samples",
    [
        [],
        [VerificationSample(is_genuine=True, score=0.8)],
        [VerificationSample(is_genuine=False, score=0.2)],
    ],
)
def test_requires_both_genuine_and_impostor_samples(samples) -> None:
    with pytest.raises(ValueError, match="genuine and one impostor"):
        evaluate_threshold(samples, threshold=0.5)


@pytest.mark.parametrize("score", [math.nan, math.inf, -math.inf, True, "0.8"])
def test_rejects_invalid_scores(score) -> None:
    with pytest.raises(ValueError, match="score"):
        evaluate_threshold(
            [
                VerificationSample(is_genuine=True, score=score),
                VerificationSample(is_genuine=False, score=0.2),
            ],
            threshold=0.5,
        )


def test_rejects_untyped_sample_and_non_boolean_label() -> None:
    with pytest.raises(ValueError, match="VerificationSample"):
        evaluate_threshold([object()], threshold=0.5)

    with pytest.raises(ValueError, match="is_genuine"):
        evaluate_threshold(
            [
                VerificationSample(is_genuine=1, score=0.8),
                VerificationSample(is_genuine=False, score=0.2),
            ],
            threshold=0.5,
        )
