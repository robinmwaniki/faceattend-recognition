"""Confidence intervals for offline evaluation proportions.

This module operates only on aggregate integer counts. It never accesses
biometric samples, images, embeddings, models, or employee records.
"""

from dataclasses import dataclass
from math import isfinite, sqrt


@dataclass(frozen=True, slots=True)
class ProportionConfidenceInterval:
    """Wilson score interval for a binomial proportion."""

    successes: int
    trials: int
    lower_bound: float
    upper_bound: float


def wilson_interval(
    successes: int, trials: int, *, z_score: float = 1.959963984540054
) -> ProportionConfidenceInterval:
    """Calculate a two-sided Wilson score interval from aggregate counts.

    The default z-score is the standard normal 97.5th percentile (nominal
    95% confidence). Callers selecting another confidence level must supply
    its corresponding positive finite z-score. This is descriptive
    uncertainty, not evidence that an evaluation dataset is representative.
    """
    if isinstance(successes, bool) or not isinstance(successes, int):
        raise ValueError("successes must be a non-negative integer")
    if isinstance(trials, bool) or not isinstance(trials, int):
        raise ValueError("trials must be a positive integer")
    if trials <= 0:
        raise ValueError("trials must be a positive integer")
    if successes < 0 or successes > trials:
        raise ValueError("successes must be between zero and trials")
    if isinstance(z_score, bool) or not isinstance(z_score, (int, float)):
        raise ValueError("z_score must be a positive finite number")
    try:
        z_score = float(z_score)
    except OverflowError as exc:
        raise ValueError("z_score must be a positive finite number") from exc
    if not isfinite(z_score) or z_score <= 0:
        raise ValueError("z_score must be a positive finite number")

    z_squared = z_score * z_score
    if not isfinite(z_squared):
        raise ValueError("z_score is too large for a finite Wilson calculation")

    try:
        trial_count = float(trials)
    except OverflowError as exc:
        raise ValueError(
            "trials must be a positive integer within the supported numeric range"
        ) from exc
    if not isfinite(trial_count):
        raise ValueError("trials must be a positive integer within the supported numeric range")

    proportion = successes / trials
    z_squared_per_trial = z_squared / trial_count
    denominator = 1 + z_squared_per_trial
    center = (proportion + z_squared_per_trial / 2) / denominator
    # Divide before multiplying by the square root: for large but finite
    # z-scores, the intermediate product can overflow even when the final
    # Wilson margin is finite.
    margin = (z_score / denominator) * sqrt(
        proportion * (1 - proportion) / trial_count
        + z_squared_per_trial / trial_count / 4
    )

    return ProportionConfidenceInterval(
        successes=successes,
        trials=trials,
        lower_bound=max(0.0, center - margin),
        upper_bound=min(1.0, center + margin),
    )
