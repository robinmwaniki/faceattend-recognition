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


def test_evaluate_curve_returns_descending_empirical_threshold_points() -> None:
    from app.evaluation.metrics import evaluate_curve

    samples = [
        VerificationSample(is_genuine=True, score=0.9),
        VerificationSample(is_genuine=True, score=0.7),
        VerificationSample(is_genuine=False, score=0.8),
        VerificationSample(is_genuine=False, score=0.1),
    ]

    points = evaluate_curve(samples)

    assert [point.threshold for point in points] == [0.9, 0.8, 0.7, 0.1]
    assert [(point.false_accept_rate, point.false_reject_rate) for point in points] == [
        (0.0, 0.5),
        (0.5, 0.5),
        (0.5, 0.0),
        (1.0, 0.0),
    ]


def test_evaluate_curve_collapses_tied_scores_into_one_threshold() -> None:
    from app.evaluation.metrics import evaluate_curve

    points = evaluate_curve(
        [
            VerificationSample(is_genuine=True, score=0.8),
            VerificationSample(is_genuine=False, score=0.8),
            VerificationSample(is_genuine=True, score=0.4),
            VerificationSample(is_genuine=False, score=0.2),
        ]
    )

    assert [point.threshold for point in points] == [0.8, 0.4, 0.2]
    assert points[0].true_accepts == 1
    assert points[0].false_accepts == 1


def test_evaluate_curve_reuses_sample_validation() -> None:
    from app.evaluation.metrics import evaluate_curve

    with pytest.raises(ValueError, match="genuine and one impostor"):
        evaluate_curve([VerificationSample(is_genuine=True, score=0.8)])


def test_threshold_metrics_include_wilson_intervals_for_far_and_frr() -> None:
    result = evaluate_threshold(
        [
            VerificationSample(is_genuine=True, score=0.91),
            VerificationSample(is_genuine=True, score=0.72),
            VerificationSample(is_genuine=False, score=0.81),
            VerificationSample(is_genuine=False, score=0.22),
        ],
        threshold=0.8,
    )

    assert result.false_accept_interval.successes == result.false_accepts == 1
    assert result.false_accept_interval.trials == result.impostor_count == 2
    assert result.false_reject_interval.successes == result.false_rejects == 1
    assert result.false_reject_interval.trials == result.genuine_count == 2
    assert (
        result.false_accept_interval.lower_bound
        < result.false_accept_rate
        < result.false_accept_interval.upper_bound
    )
    assert (
        result.false_reject_interval.lower_bound
        < result.false_reject_rate
        < result.false_reject_interval.upper_bound
    )


def test_zero_false_accepts_have_nonzero_upper_confidence_bound() -> None:
    result = evaluate_threshold(
        [
            VerificationSample(is_genuine=True, score=0.9),
            VerificationSample(is_genuine=False, score=0.1),
            VerificationSample(is_genuine=False, score=0.2),
        ],
        threshold=0.5,
    )

    assert result.false_accept_rate == 0
    assert result.false_accept_interval.lower_bound == 0
    assert result.false_accept_interval.upper_bound > 0


@pytest.mark.parametrize("threshold", [10**400, -(10**400)])
def test_rejects_integer_threshold_outside_float_range(threshold) -> None:
    with pytest.raises(ValueError, match="threshold"):
        evaluate_threshold(
            [
                VerificationSample(is_genuine=True, score=0.8),
                VerificationSample(is_genuine=False, score=0.2),
            ],
            threshold=threshold,
        )


def test_rejects_integer_score_outside_float_range() -> None:
    with pytest.raises(ValueError, match="score"):
        evaluate_threshold(
            [
                VerificationSample(is_genuine=True, score=10**400),
                VerificationSample(is_genuine=False, score=0.2),
            ],
            threshold=0.5,
        )
