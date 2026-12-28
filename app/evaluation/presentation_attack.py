"""Offline presentation-attack metric calculations; no liveness model is included."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

from app.evaluation.confidence import ProportionConfidenceInterval, wilson_interval


@dataclass(frozen=True, slots=True)
class PresentationAttackSample:
    """One labelled bona-fide or presentation-attack score."""

    is_attack: bool
    bona_fide_score: float


@dataclass(frozen=True, slots=True)
class PresentationAttackMetrics:
    """APCER/BPCER counts, rates and Wilson intervals at one threshold."""

    threshold: float
    attack_count: int
    bona_fide_count: int
    attack_accepts: int
    attack_rejects: int
    bona_fide_accepts: int
    bona_fide_rejects: int
    apcer: float
    bpcer: float
    apcer_interval: ProportionConfidenceInterval
    bpcer_interval: ProportionConfidenceInterval


def _finite_float(value: int | float, field: str) -> float:
    """Convert a numeric input to a finite float without leaking overflow errors."""
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError(f"{field} must be a finite number") from exc
    if not isfinite(result):
        raise ValueError(f"{field} must be a finite number")
    return result


def evaluate_presentation_attack_threshold(
    samples: Sequence[PresentationAttackSample], threshold: float
) -> PresentationAttackMetrics:
    """Compute APCER/BPCER and nominal 95% Wilson intervals.

    Higher scores mean stronger bona-fide confidence. Intervals quantify
    binomial sampling uncertainty for the supplied counts only. This function
    evaluates numeric scores; it does not detect attacks, select thresholds,
    or establish real-world liveness performance.
    """
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise ValueError("threshold must be a finite number")
    threshold_value = _finite_float(threshold, "threshold")
    if not samples:
        raise ValueError("at least one attack and one bona-fide sample are required")

    attack_count = bona_fide_count = 0
    attack_accepts = attack_rejects = bona_fide_accepts = bona_fide_rejects = 0

    for sample in samples:
        if not isinstance(sample, PresentationAttackSample):
            raise ValueError("samples must contain PresentationAttackSample values")
        if not isinstance(sample.is_attack, bool):
            raise ValueError("is_attack must be a boolean")
        score = sample.bona_fide_score
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError("bona_fide_score must be a finite number")
        score_value = _finite_float(score, "bona_fide_score")

        accepted_as_bona_fide = score_value >= threshold_value
        if sample.is_attack:
            attack_count += 1
            if accepted_as_bona_fide:
                attack_accepts += 1
            else:
                attack_rejects += 1
        else:
            bona_fide_count += 1
            if accepted_as_bona_fide:
                bona_fide_accepts += 1
            else:
                bona_fide_rejects += 1

    if attack_count == 0 or bona_fide_count == 0:
        raise ValueError("at least one attack and one bona-fide sample are required")

    return PresentationAttackMetrics(
        threshold=threshold_value,
        attack_count=attack_count,
        bona_fide_count=bona_fide_count,
        attack_accepts=attack_accepts,
        attack_rejects=attack_rejects,
        bona_fide_accepts=bona_fide_accepts,
        bona_fide_rejects=bona_fide_rejects,
        apcer=attack_accepts / attack_count,
        bpcer=bona_fide_rejects / bona_fide_count,
        apcer_interval=wilson_interval(attack_accepts, attack_count),
        bpcer_interval=wilson_interval(bona_fide_rejects, bona_fide_count),
    )
