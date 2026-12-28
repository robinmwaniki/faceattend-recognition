# Offline ROC and DET curve points

The evaluation module can produce empirical verification operating points from an explicitly supplied sequence of labelled similarity scores. It is a pure numeric helper: it does not load images, embeddings, model weights, employee records or datasets.

## Usage

`evaluate_curve(samples)` returns one point for each distinct observed score, ordered from highest threshold to lowest. Each point includes FAR and FRR from the existing threshold evaluator.

- ROC coordinates are `(FAR, 1 - FRR)`.
- DET coordinates are `(FAR, FRR)`.
- Equal scores share one threshold, preserving the evaluator's inclusive `score >= threshold` decision rule.
- Both genuine and impostor samples are required.

## Limitations

- This is a threshold sweep over supplied scores, not a model benchmark.
- It does not select an operating threshold or make a business-risk decision.
- Each operating point includes nominal 95% Wilson intervals for FAR and FRR. These quantify binomial uncertainty in the supplied counts only; they do not correct for repeated identities, sampling bias or dataset shift.
- It does not compute subgroup metrics, calibration-set separation, or statistical significance.
- It does not validate dataset provenance, lawful basis, representativeness, or quality.
- No real or employee biometric data is included in tests; fixtures are synthetic numeric values.

A production model decision still requires the full evidence and approvals in MODEL_EVALUATION.md. Recognition remains disabled; these calculations do not authorize inference or biometric collection.
