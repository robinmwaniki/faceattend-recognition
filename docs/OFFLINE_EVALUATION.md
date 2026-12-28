# Offline verification metric helper

This module provides deterministic, model-independent calculations for a future
approved verification evaluation. It accepts only labelled numeric scores; it
does not load images, embeddings, models, biometric templates, or employee data.

## Metric convention

- A score greater than or equal to the explicitly supplied threshold is treated
  as an accepted match.
- False acceptance rate (FAR) is false accepts divided by impostor comparisons.
- False rejection rate (FRR) is false rejects divided by genuine comparisons.
- Both genuine and impostor observations are required. Undefined rates are
  rejected rather than silently reported as zero.
- Each rate includes a nominal 95% Wilson score interval calculated from its
  corresponding error count and comparison count.
- Non-finite scores and thresholds are rejected.

The intervals describe binomial sampling uncertainty in the supplied counts.
They do not correct for repeated observations from the same identity, biased
sampling, dataset shift, or non-representative evaluation data. Evaluation
protocols must account for those limitations separately.

## Example

The tests use synthetic numeric fixtures only. Their outputs validate arithmetic
and boundary behavior; they are not accuracy evidence and must never be cited as
FaceAttend model performance. A zero observed FAR or FRR must not be presented
as zero risk: the upper Wilson confidence bound remains positive for finite
sample sizes.

## Limitations and approval gate

This helper does not choose or recommend a threshold, build ROC/DET curves,
assess demographic performance, or evaluate presentation attacks. A future
approved benchmark must pin the exact model, weights, preprocessing, runtime
and hardware; use a governed representative dataset with identity-disjoint
splits; report sample counts and uncertainty; and preserve the dataset outside
this repository.

No model or weights are selected or enabled by this change. The recognition
service remains disabled until licensing, provenance, privacy, security,
performance and evaluation reviews are completed and approved. Runtime
recognition endpoints do not call this offline helper.
