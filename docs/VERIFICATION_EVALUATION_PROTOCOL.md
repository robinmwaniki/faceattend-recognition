# Verification evaluation protocol (pre-approval)

This document defines the evidence and separation rules for a future, formally
approved one-to-one verification evaluation. It is a protocol, not a report:
no model, dataset, threshold, or operating point is currently approved.

## Current status

**NOT APPROVED — do not collect or process employee biometric data for this
evaluation.** The model and dataset licensing, provenance, privacy/legal,
security, and risk-owner approvals described in
[MODEL_EVALUATION.md](MODEL_EVALUATION.md) are prerequisites. This protocol
does not authorize collection, enrollment, inference, or deployment.

## Required dataset governance record

Before evaluation, the designated data and privacy owners must document:

- lawful basis, purpose limitation, notice/consent requirements as applicable,
  retention/deletion schedule, access controls, encryption, and incident process;
- source, collection method, collection period, provenance, licence/rights,
  inclusion/exclusion criteria, and known limitations;
- the unit of analysis (identity, capture session, and comparison), repeated
  observations, duplicate handling, and rules for missing or invalid samples;
- target population, deployment context, device/browser/hardware coverage, and
  a justified sampling plan;
- subgroup evaluation rationale, lawful handling, minimum reporting-cell
  policy, and restrictions on access to sensitive attributes.

Do not place raw images, embeddings, employee identifiers, or sensitive
attributes in this repository. Evaluation artifacts must remain in an
approved, access-controlled environment.

## Split and leakage controls

1. Assign pseudonymous identity groups before generating comparisons.
2. Keep identities mutually exclusive across enrollment/reference,
   development/calibration, and final holdout test partitions.
3. Keep captures and sessions belonging to one identity in the same partition;
   do not split repeated captures across partitions.
4. Fit preprocessing choices and select candidate thresholds using development
   data only. Record the selection rule before inspecting holdout results.
5. Lock the final holdout partition and evaluate it once for the pre-registered
   model, preprocessing, threshold, and runtime configuration.
6. Any change to weights, preprocessing, threshold, or runtime after holdout
   inspection requires a new untouched holdout or a documented re-evaluation
   plan approved by the risk owner.

## Required reporting

For every partition and operating point, report:

- exact model/weights digest, preprocessing and runtime versions;
- number of identities, sessions, genuine comparisons, and impostor comparisons;
- false accepts, false rejects, FAR, FRR, and nominal 95% Wilson intervals;
- comparison-generation and sampling rules, threshold-selection method, and
  the reason the operating point is acceptable for the stated use;
- subgroup results only where lawfully collected and sufficiently supported,
  including denominators, uncertainty, missingness, and limitations;
- failures, exclusions, uncertainty, operational fallback, and deviations from
  the pre-registered protocol.

Wilson intervals on comparison counts assume binomial observations and do not
correct for correlated comparisons from repeated identities. Do not interpret
them as identity-level uncertainty. Where repeated comparisons are present,
the statistical plan must use an appropriate identity-clustered method (for
example, identity-level resampling) and explain its assumptions. Do not report
a zero observed error rate as zero risk.

## Approval and release gate

The technical, security, privacy/legal, data-governance, and risk owners must
review the completed evidence and explicitly approve the exact model,
dataset, protocol, threshold, target hardware, and intended deployment scope.
Record reviewer roles, decision, date, artifact digests, limitations, and
expiry/review triggers. A successful offline calculation or CI run is not
approval.

Until that decision is recorded, evaluation remains synthetic/offline only,
and recognition, embedding generation, liveness, capture upload, and runtime
verification remain disabled.
