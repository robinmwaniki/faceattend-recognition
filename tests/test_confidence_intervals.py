import math

import pytest

from app.evaluation.confidence import wilson_interval


def test_wilson_interval_returns_expected_95_percent_interval() -> None:
    result = wilson_interval(5, 10)

    assert result.successes == 5
    assert result.trials == 10
    assert result.lower_bound == pytest.approx(0.2366, abs=0.0001)
    assert result.upper_bound == pytest.approx(0.7634, abs=0.0001)


def test_wilson_interval_handles_zero_and_all_successes_without_degenerate_bounds() -> None:
    zero = wilson_interval(0, 20)
    all_successes = wilson_interval(20, 20)

    assert zero.lower_bound == 0.0
    assert zero.upper_bound > 0.0
    assert all_successes.upper_bound == 1.0
    assert all_successes.lower_bound < 1.0


def test_wilson_interval_is_bounded_and_contains_observed_rate() -> None:
    for successes, trials in ((0, 1), (1, 1), (3, 10), (97, 100)):
        result = wilson_interval(successes, trials)
        observed = successes / trials

        assert 0.0 <= result.lower_bound <= observed
        assert observed <= result.upper_bound <= 1.0


@pytest.mark.parametrize("successes,trials", [(-1, 5), (6, 5), (0, 0), (1, -1)])
def test_rejects_out_of_range_counts(successes, trials) -> None:
    with pytest.raises(ValueError):
        wilson_interval(successes, trials)


@pytest.mark.parametrize("successes", [True, 1.5, "1"])
def test_rejects_invalid_success_count(successes) -> None:
    with pytest.raises(ValueError, match="successes"):
        wilson_interval(successes, 5)


@pytest.mark.parametrize("trials", [True, 1.5, "5"])
def test_rejects_invalid_trial_count(trials) -> None:
    with pytest.raises(ValueError, match="trials"):
        wilson_interval(1, trials)


@pytest.mark.parametrize("z_score", [0, -1, math.nan, math.inf, True, "1.96", 1e308])
def test_rejects_invalid_or_overflowing_z_score(z_score) -> None:
    with pytest.raises(ValueError, match="z_score"):
        wilson_interval(1, 5, z_score=z_score)


@pytest.mark.parametrize("z_score", [10**400])
def test_rejects_integer_z_score_outside_float_range(z_score) -> None:
    with pytest.raises(ValueError, match="z_score"):
        wilson_interval(1, 5, z_score=z_score)


def test_wilson_interval_handles_large_finite_trial_counts() -> None:
    trials = 10**200
    result = wilson_interval(trials // 2, trials)

    assert math.isfinite(result.lower_bound)
    assert math.isfinite(result.upper_bound)
    assert 0.0 <= result.lower_bound <= 0.5 <= result.upper_bound <= 1.0


def test_wilson_interval_rejects_trial_counts_outside_float_range() -> None:
    with pytest.raises(ValueError, match="trials"):
        wilson_interval(0, 10**400)


def test_wilson_interval_avoids_intermediate_overflow_for_large_finite_z_score() -> None:
    result = wilson_interval(1, 1, z_score=1e154)

    assert math.isfinite(result.lower_bound)
    assert math.isfinite(result.upper_bound)
    assert result.lower_bound == 0.0
    assert result.upper_bound == pytest.approx(1.0)
