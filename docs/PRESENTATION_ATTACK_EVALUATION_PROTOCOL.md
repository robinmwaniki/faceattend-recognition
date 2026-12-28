# Presentation-attack evaluation protocol (pre-approval)

This protocol defines evidence required before any presentation-attack detection
or liveness claim can be made for a deployed kiosk. It is a governance and test
plan only; it does not implement liveness detection or authorize biometric
collection.

## Current status

**NOT APPROVED — no model, threshold, attack instrument, dataset or deployment
configuration is approved.** Do not collect employee biometric data or run
recognition/liveness inference under this protocol. Model licensing, data
governance, privacy/legal, security and risk-owner approvals remain prerequisites.

## Evaluation scope and safety

- Use only a controlled, access-restricted test environment and synthetic or
  explicitly authorized test-subject data under a documented lawful basis.
- Do not use production kiosks, production attendance records or unsuspecting
  employees for evaluation.
- Define the intended claim narrowly: which presentation-attack classes,
  sensor, camera, illumination, display, distance range and environmental
  conditions are in scope, and which are explicitly out of scope.
- Record the test operator, authorization, test window, device identifiers,
  firmware/browser versions and chain of custody for test artifacts.
- Keep source images, video, biometric templates and embeddings out of this
  repository and ordinary logs. Store any authorized test material only in
  the approved restricted environment with retention and deletion controls.
- A detector's result must never be treated as proof that a person is physically
  present or that an identity is correct without separate validated controls.

## Pre-registered test matrix

Before testing, the technical and risk owners must approve a matrix covering,
where relevant to the intended deployment:

- bona fide presentations across the supported user and operating conditions;
- printed-photo presentation;
- presentation of imagery on electronic displays, including replayed media;
- supported camera and kiosk variations, including focus, exposure and
  illumination changes;
- realistic environmental variation, such as glare and background changes;
- failure and edge conditions: low-quality input, occlusion, camera disconnect,
  timeout, unavailable model and malformed or unsupported input.

For every cell, specify the rationale, controlled variables, sample/session
count, independent test unit, expected safe behavior and exclusions. Do not
claim coverage for an attack class or condition that was not tested.

## Split, independence and leakage controls

1. Assign test-subject identities and capture sessions to disjoint development,
   calibration and final holdout partitions.
2. Keep all captures from one subject and session in a single partition.
3. Keep physical test instruments and recorded replay sources disjoint across
   partitions where feasible; document any unavoidable reuse.
4. Select thresholds and tune preprocessing on development/calibration data
   only. Pre-register the operating point before opening holdout results.
5. Run the locked holdout once for the frozen model, weights, preprocessing,
   threshold and device configuration.
6. If any of those components changes after holdout inspection, require a new
   untouched holdout or an approved re-evaluation plan.

## Required metrics and reporting

Report, with numerators, denominators and nominal 95% confidence intervals:

- APCER per tested presentation-attack instrument/class;
- BPCER for bona fide presentations;
- ACER only as a descriptive aggregate, never as a substitute for APCER and
  BPCER separately;
- results by relevant test condition and supported device configuration;
- invalid-input, timeout, unavailable-model and fail-closed behavior;
- sample/session counts, exclusions, missingness, uncertainty and protocol
  deviations.

Do not pool materially different attack classes into a single rate if that
would hide a weak class. Zero observed accepted attacks does not establish zero
risk. Comparison or capture observations clustered by subject, session or
instrument are not independent Bernoulli trials; the statistical plan must
account for clustering (for example, subject/session-level resampling) and
state its assumptions. Do not interpret a simple Wilson interval as correcting
for correlated observations.

## Acceptance and fallback

The risk owner must set class-specific acceptance criteria before holdout
evaluation. A failed or inconclusive result must fail closed: no recognition
assertion, no attendance action and no automatic retry using retained biometric
material. The kiosk must provide a documented non-biometric/manual fallback
that does not penalize a user for a camera, network or model failure.

Record the exact model/weights digest, licence evidence, dataset provenance,
test matrix, device/runtime versions, threshold, metrics, confidence intervals,
limitations, reviewers, decision date and re-evaluation triggers. Require
technical, security, privacy/legal and operational sign-off for the exact
configuration and deployment scope.

## Release gate

An offline metric calculation, passing CI, or a small controlled demonstration
is not evidence of production readiness. Until all approvals and physical kiosk
acceptance are documented, liveness and recognition remain disabled; capture,
upload and employee biometric processing remain unavailable.
