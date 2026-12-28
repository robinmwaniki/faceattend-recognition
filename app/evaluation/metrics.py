"""Pure offline verification metrics for approved evaluation datasets.

This module never loads images, embeddings, models, or employee records.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

from app.evaluation.confidence import ProportionConfidenceInterval, wilson_interval


@dataclass(frozen=True, slots=True)
class VerificationSample:
    """One labelled score from an offline evaluation run."""

    is_genuine: bool
    score: float


@dataclass(frozen=True, slots=True)
class VerificationMetrics:
    """Confusion counts, rates and nominal 95% Wilson intervals."""

    threshold: float
    genuine_count: int
    impostor_count: int
    true_accepts: int
    false_rejects: int
    false_accepts: int
    true_rejects: int
    false_accept_rate: float
    false_reject_rate: float
    false_accept_interval: ProportionConfidenceInterval
    false_reject_interval: ProportionConfidenceInterval


def _finite_float(value: int | float, field: str) -> float:
    """Convert a numeric input to a finite float without leaking overflow errors."""
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError(f"{field} must be a finite number") from exc
    if not isfinite(result):
        raise ValueError(f"{field} must be a finite number")
    return result


def evaluate_threshold(
    samples: Sequence[VerificationSample], threshold: float
) -> VerificationMetrics:
    """Evaluate scores and nominal 95% FAR/FRR Wilson intervals.

    Higher scores are treated as stronger matches. Intervals quantify
    binomial sampling uncertainty for the supplied aggregate counts only.
    Both genuine and impostor samples are required. The caller is responsible
    for dataset governance and threshold selection.
    """
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise ValueError("threshold must be a finite number")
    threshold_value = _finite_float(threshold, "threshold")
    if not samples:
        raise ValueError("at least one genuine and one impostor sample are required")

    genuine_count = impostor_count = 0
    true_accepts = false_rejects = false_accepts = true_rejects = 0

    for sample in samples:
        if not isinstance(sample, VerificationSample):
            raise ValueError("samples must contain VerificationSample values")
        if not isinstance(sample.is_genuine, bool):
            raise ValueError("is_genuine must be a boolean")
        if isinstance(sample.score, bool) or not isinstance(sample.score, (int, float)):
            raise ValueError("score must be a finite number")
        score = _finite_float(sample.score, "score")

        accepted = score >= threshold_value
        if sample.is_genuine:
            genuine_count += 1
            if accepted:
                true_accepts += 1
            else:
                false_rejects += 1
        else:
            impostor_count += 1
            if accepted:
                false_accepts += 1
            else:
                true_rejects += 1

    if genuine_count == 0 or impostor_count == 0:
        raise ValueError("at least one genuine and one impostor sample are required")

    return VerificationMetrics(
        threshold=threshold_value,
        genuine_count=genuine_count,
        impostor_count=impostor_count,
        true_accepts=true_accepts,
        false_rejects=false_rejects,
        false_accepts=false_accepts,
        true_rejects=true_rejects,
        false_accept_rate=false_accepts / impostor_count,
        false_reject_rate=false_rejects / genuine_count,
        false_accept_interval=wilson_interval(false_accepts, impostor_count),
        false_reject_interval=wilson_interval(false_rejects, genuine_count),
    )


def evaluate_curve(
    samples: Sequence[VerificationSample],
) -> tuple[VerificationMetrics, ...]:
    """Return empirical ROC/DET operating points at each observed score.

    Thresholds are returned from highest to lowest. Each point contains FAR
    and FRR, from which a ROC point (FAR, 1 - FRR) or DET point
    (FAR, FRR) can be plotted. This helper does not select an operating
    threshold or estimate a production operating point.
    """
    # Reuse the strict validation and class-balance checks in the threshold evaluator.
    evaluate_threshold(samples, threshold=0.0)
    thresholds = sorted({float(sample.score) for sample in samples}, reverse=True)
    return tuple(evaluate_threshold(samples, threshold=value) for value in thresholds)
