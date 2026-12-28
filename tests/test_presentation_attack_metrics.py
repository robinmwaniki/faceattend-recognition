import math

import pytest

from app.evaluation.presentation_attack import (
    PresentationAttackSample,
    evaluate_presentation_attack_threshold,
)


def test_calculates_apcer_and_bpcer_from_labeled_scores() -> None:
    samples = [
        PresentationAttackSample(is_attack=True, bona_fide_score=0.9),
        PresentationAttackSample(is_attack=True, bona_fide_score=0.1),
        PresentationAttackSample(is_attack=False, bona_fide_score=0.8),
        PresentationAttackSample(is_attack=False, bona_fide_score=0.3),
    ]

    result = evaluate_presentation_attack_threshold(samples, threshold=0.5)

    assert result.attack_accepts == 1
    assert result.attack_rejects == 1
    assert result.bona_fide_accepts == 1
    assert result.bona_fide_rejects == 1
    assert result.apcer == 0.5
    assert result.bpcer == 0.5


def test_score_equal_to_threshold_is_accepted_as_bona_fide() -> None:
    result = evaluate_presentation_attack_threshold(
        [
            PresentationAttackSample(is_attack=True, bona_fide_score=0.5),
            PresentationAttackSample(is_attack=False, bona_fide_score=0.5),
        ],
        threshold=0.5,
    )

    assert result.attack_accepts == 1
    assert result.bona_fide_accepts == 1


@pytest.mark.parametrize("threshold", [math.nan, math.inf, -math.inf, True, "0.5"])
def test_rejects_invalid_threshold(threshold) -> None:
    with pytest.raises(ValueError, match="threshold"):
        evaluate_presentation_attack_threshold(
            [
                PresentationAttackSample(is_attack=True, bona_fide_score=0.9),
                PresentationAttackSample(is_attack=False, bona_fide_score=0.1),
            ],
            threshold=threshold,
        )


@pytest.mark.parametrize(
    "samples",
    [
        [],
        [PresentationAttackSample(is_attack=True, bona_fide_score=0.9)],
        [PresentationAttackSample(is_attack=False, bona_fide_score=0.1)],
    ],
)
def test_requires_attack_and_bona_fide_samples(samples) -> None:
    with pytest.raises(ValueError, match="attack and one bona-fide"):
        evaluate_presentation_attack_threshold(samples, threshold=0.5)


@pytest.mark.parametrize("score", [math.nan, math.inf, -math.inf, True, "0.9"])
def test_rejects_invalid_scores(score) -> None:
    with pytest.raises(ValueError, match="bona_fide_score"):
        evaluate_presentation_attack_threshold(
            [
                PresentationAttackSample(is_attack=True, bona_fide_score=score),
                PresentationAttackSample(is_attack=False, bona_fide_score=0.1),
            ],
            threshold=0.5,
        )


def test_rejects_untyped_sample_and_non_boolean_label() -> None:
    with pytest.raises(ValueError, match="PresentationAttackSample"):
        evaluate_presentation_attack_threshold([object()], threshold=0.5)

    with pytest.raises(ValueError, match="is_attack"):
        evaluate_presentation_attack_threshold(
            [
                PresentationAttackSample(is_attack=1, bona_fide_score=0.9),
                PresentationAttackSample(is_attack=False, bona_fide_score=0.1),
            ],
            threshold=0.5,
        )


def test_reports_wilson_intervals_for_apcer_and_bpcer() -> None:
    result = evaluate_presentation_attack_threshold(
        [
            PresentationAttackSample(is_attack=True, bona_fide_score=0.9),
            PresentationAttackSample(is_attack=True, bona_fide_score=0.1),
            PresentationAttackSample(is_attack=False, bona_fide_score=0.8),
            PresentationAttackSample(is_attack=False, bona_fide_score=0.3),
        ],
        threshold=0.5,
    )

    assert result.apcer_interval.successes == result.attack_accepts == 1
    assert result.apcer_interval.trials == result.attack_count == 2
    assert result.bpcer_interval.successes == result.bona_fide_rejects == 1
    assert result.bpcer_interval.trials == result.bona_fide_count == 2
    assert result.apcer_interval.lower_bound < result.apcer < result.apcer_interval.upper_bound
    assert result.bpcer_interval.lower_bound < result.bpcer < result.bpcer_interval.upper_bound


def test_zero_observed_attack_accepts_still_reports_nonzero_upper_uncertainty() -> None:
    result = evaluate_presentation_attack_threshold(
        [
            PresentationAttackSample(is_attack=True, bona_fide_score=0.1),
            PresentationAttackSample(is_attack=True, bona_fide_score=0.2),
            PresentationAttackSample(is_attack=False, bona_fide_score=0.9),
        ],
        threshold=0.5,
    )

    assert result.apcer == 0
    assert result.apcer_interval.lower_bound == 0
    assert result.apcer_interval.upper_bound > 0


@pytest.mark.parametrize("threshold", [10**400, -(10**400)])
def test_rejects_integer_threshold_outside_float_range(threshold) -> None:
    with pytest.raises(ValueError, match="threshold"):
        evaluate_presentation_attack_threshold(
            [
                PresentationAttackSample(is_attack=True, bona_fide_score=0.9),
                PresentationAttackSample(is_attack=False, bona_fide_score=0.1),
            ],
            threshold=threshold,
        )


def test_rejects_integer_score_outside_float_range() -> None:
    with pytest.raises(ValueError, match="bona_fide_score"):
        evaluate_presentation_attack_threshold(
            [
                PresentationAttackSample(is_attack=True, bona_fide_score=10**400),
                PresentationAttackSample(is_attack=False, bona_fide_score=0.1),
            ],
            threshold=0.5,
        )
