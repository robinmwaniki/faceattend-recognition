# Offline presentation-attack metric helper

This helper calculates metrics from already-labelled numeric scores. It does not
implement a liveness detector, inspect images, load model weights, or establish
that a camera capture is bona fide.

## Metric convention

- Scores represent bona-fide confidence; higher values are accepted as bona fide.
- APCER is the proportion of presentation-attack samples incorrectly accepted.
- BPCER is the proportion of bona-fide samples incorrectly rejected.
- Both attack and bona-fide observations are required for defined rates.
- Non-finite thresholds/scores and invalid labels are rejected.

Synthetic numeric unit tests validate only arithmetic and boundary behavior.
They are not spoof-resistance evidence and must not be reported as model results.

## Required evaluation before any pilot

A real evaluation requires an approved model and licence, governed evaluation
protocol, representative bona-fide and attack presentations, documented attack
species (including print and display replay where applicable), sample counts,
confidence intervals, and target kiosk hardware/browser testing. Report results
by attack category rather than hiding weak categories in an aggregate. Record
genuine-user rejection and operational fallback behavior.

Do not use employee biometric data or conduct physical spoof testing before
privacy/legal approval, documented safeguards and a designated test owner.
Liveness is not proof of physical presence and must never be described as
perfect. No runtime endpoint calls this helper; recognition remains disabled.
