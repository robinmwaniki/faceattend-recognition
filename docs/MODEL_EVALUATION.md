# Recognition Model Evaluation and Approval Gate

**Status: no model selected.** This document defines the evidence required before a model or pretrained weights may be adopted. Popularity or a permissive code-library licence alone is not approval.

## Required review

1. **Commercial licence:** identify the exact model and weights, licence version, attribution obligations, redistribution and hosted-service restrictions, and commercial-use permissions. Obtain legal review where terms are ambiguous.
2. **Provenance and security:** record publisher, source URL, checksum, training-data disclosures where available, release history, known vulnerabilities and supply-chain risks.
3. **Accuracy:** evaluate false acceptance (FAR), false rejection (FRR), ROC/DET curves and threshold behavior on a governed, representative test set.
4. **Population performance:** measure performance across relevant demographic groups and capture conditions; investigate material disparities before any pilot.
5. **Presentation attacks:** separately evaluate printed-photo, screen replay, video replay and other realistic attacks. Liveness is not proof of physical location and is never perfect.
6. **Performance:** measure end-to-end latency, throughput, memory and CPU/GPU requirements on candidate kiosk hardware under expected arrival bursts.
7. **Operations:** document model versioning, rollback, monitoring, drift review, update process and reproducibility.
8. **Privacy:** document purpose limitation, lawful basis, DPIA/privacy review, retention, access control, encryption and verified deletion requirements.

## Test data rules

- Use synthetic fixtures for ordinary unit and contract tests.
- Do not commit real employee images, biometric templates or model-generated embeddings.
- Any evaluation involving people requires prior approval, documented lawful basis, notices, access controls, retention limits and appropriate privacy/legal review.
- Keep evaluation datasets in an approved restricted environment, not this source repository.

## Approval record

A model cannot be enabled until the exact model/weights, licence evidence, evaluation results, deployment target, risk owner and approval date are recorded and approved. Until then, all recognition capabilities remain disabled.

## Candidate evaluation scorecard

Create one completed copy of this scorecard for each exact model-and-weights combination. Do not compare a model name without pinning the implementation, weights, preprocessing, runtime and licence.

| Evidence area | Required evidence | Result / reference | Reviewer |
|---|---|---|---|
| Identity and provenance | Model name/version, publisher, source URL, immutable revision, weights filename and SHA-256, release date | Pending | Pending |
| Licence | Code licence and weights licence separately; commercial use, hosted use, redistribution, attribution and modification terms | Pending | Pending |
| Security | Dependency and model-file scan, source integrity, known advisories, deserialization risk and update policy | Pending | Pending |
| Evaluation data | Dataset owner, approval, lawful basis, notices, consent/other applicable basis, collection protocol, retention and deletion evidence | Pending | Pending |
| Verification accuracy | FAR, FRR, ROC/DET, confidence intervals, threshold-selection method and per-condition breakdown | Pending | Pending |
| Population performance | Metrics by approved demographic and capture-condition strata; sample sizes and uncertainty; disparity analysis | Pending | Pending |
| Presentation attacks | Attack categories, bona fide/attack sample counts, APCER, BPCER and attack-specific results | Pending | Pending |
| Image quality | Failure-to-acquire rate and rejection reasons under expected lighting, pose, blur and occlusion | Pending | Pending |
| Runtime performance | Hardware/OS/runtime versions, warm/cold latency percentiles, throughput, peak memory and CPU/GPU use | Pending | Pending |
| Operational readiness | Version pinning, reproducible build, monitoring, rollback, model update and incident procedures | Pending | Pending |
| Privacy and governance | Data-flow review, DPIA/privacy approval, access controls, encryption, retention and deletion verification | Pending | Pending |

A blank or unsupported result is **unknown**, not a pass. Record the evidence location and evaluation date; do not replace missing evidence with vendor claims.

## Benchmark protocol

1. Pin the source revision, model weights checksum, preprocessing pipeline, inference runtime, hardware and dependency lockfile.
2. Separate development, threshold-calibration and final evaluation data. Prevent identities or near-duplicate captures from leaking across splits.
3. Define the operating threshold using calibration data and a documented business risk decision. Do not tune the threshold on the final evaluation set.
4. Report confidence intervals and sample counts with FAR/FRR and presentation-attack metrics. Report subgroup results only where sample sizes support meaningful interpretation; otherwise mark them inconclusive.
5. Measure end-to-end latency from request receipt through bounded result serialization, including image decode and preprocessing. Report p50, p95 and p99 under expected kiosk concurrency.
6. Repeat the benchmark from a clean environment and preserve scripts, configuration, dependency versions and non-biometric aggregate results. Keep restricted datasets and any biometric material outside Git.
7. Record limitations, failed tests, unresolved risks and the person accountable for accepting each residual risk.

## Decision record

| Field | Required value |
|---|---|
| Candidate and exact version | Pending |
| Weights checksum | Pending |
| Licence and legal review reference | Pending |
| Evaluation report reference | Pending |
| Privacy/security review reference | Pending |
| Deployment hardware and runtime | Pending |
| Residual risks and mitigations | Pending |
| Decision | **NOT APPROVED — no candidate evidence recorded** |
| Risk owner and approver | Pending |
| Decision date | Pending |

Approval requires all mandatory evidence to be reviewed by the designated technical, security and privacy/legal owners. This scorecard is a process artifact; it does not approve a model, enable recognition endpoints or authorize collection of employee biometrics.


## Preliminary public-source licence research (27 December 2026)

This is desk research only. It is not legal advice, a vendor quote, a licence grant, or model approval. Exact weight files and governing terms must be reviewed before any download or deployment.

| Candidate family | Public-source finding | FaceAttend disposition |
|---|---|---|
| InsightFace model packages (including `buffalo_l` / `antelopev2`) | The upstream project states that its inference code is MIT licensed, while pretrained model weights are restricted to non-commercial research. Its current model documentation directs commercial users to obtain separate licensing for the weights. | **Not cleared for commercial use.** Keep as a research candidate only if a written commercial licence for the exact weights is obtained and reviewed. |
| AdaFace pretrained checkpoints | The upstream AdaFace project states that pretrained models are free for non-commercial research and that commercial use requires a licence from MSU Technologies. | **Not cleared for commercial use.** Require written permission for the exact checkpoint, training-data provenance and redistribution/deployment terms. |

### Primary references

- InsightFace upstream licence statement: https://github.com/deepinsight/insightface#license
- InsightFace model-zoo licence guidance: https://github.com/deepinsight/insightface/tree/master/python-package/docs
- AdaFace upstream pretrained-model and licence statement: https://github.com/mk-minchul/AdaFace#pretrained-models
- NIST Face Recognition Vendor Test (FRVT), including 1:1 verification and demographic-effects evaluation: https://www.nist.gov/programs-projects/face-recognition-vendor-test-frvt

### Research implications

1. A permissive licence on inference code does not grant rights to separately distributed pretrained weights or their training data.
2. Neither candidate is approved for a commercial employee-attendance deployment on the evidence above.
3. No model accuracy, demographic parity, liveness capability, or kiosk-hardware performance is inferred from these licence statements. Those require independent evaluation using an approved and representative protocol.
4. NIST publishes demographic-effects work and ongoing 1:1 verification evaluations; FaceAttend must still validate its own operating conditions and cannot substitute vendor rankings for local evidence.
5. Before procurement, obtain the exact model/weights identifier, immutable download source, SHA-256, complete licence text, training-data provenance disclosures, update policy and written commercial-use authorization.

**Current decision remains: NOT APPROVED.** No weights are downloaded or bundled, no inference endpoint is enabled, and no employee biometric data is collected for evaluation by this change.

## Additional candidate screening — Qualcomm MobileFaceNet (27 December 2026)

Qualcomm's public AI Hub model card identifies a MobileFaceNet checkpoint with an Apache-2.0 model licence, a 112×112 input, a 128-dimensional embedding, and a stated training basis of MS-Celeb-1M. Qualcomm also publishes device-specific runtime profiling. These are useful screening facts, not proof that the exact artifact is suitable for FaceAttend.

**Disposition: NOT APPROVED; do not download or integrate yet.**

Reasons and required follow-up:

1. The public model card names MS-Celeb-1M as training data. The dataset's published Microsoft Research licence states non-commercial academic research use only, and the dataset was subsequently withdrawn. The legal effect of those dataset terms on this particular downstream checkpoint is not resolved by the model card's Apache-2.0 label.
2. The exact checkpoint provenance, training run, dataset version, rights-holder authorization and any downstream rights clearance must be confirmed in writing by Qualcomm and/or the original model publisher.
3. Qualcomm's published benchmark and hardware profiling are vendor-reported. They do not establish FAR/FRR, demographic performance, spoof resistance or performance on FaceAttend's target kiosk hardware.
4. The current public card describes a two-stage pipeline with RetinaFace detection and MobileFaceNet embeddings. Each exact component and weight file requires its own provenance, licence and security review.
5. Do not treat the model's Apache-2.0 metadata as resolving dataset rights, biometric legal basis, privacy obligations or the suitability of the system for employee attendance.

Primary public references:

- Qualcomm AI Hub MobileFaceNet model card and model licence: https://aihub.qualcomm.com/models/mobile_facenet
- Qualcomm model repository/model card: https://huggingface.co/qualcomm/MobileFaceNet
- Microsoft Research License Agreement for MS-Celeb-1M (non-commercial use only): https://frchallenge.github.io/assets/MSR-LA%20Data-MSCeleb.pdf
- IEEE Computer Society dataset guidance discussing withdrawn datasets: https://computer-assist.freshdesk.com/support/solutions/articles/157000006281-about-datasets

This screening does not change the decision record: **NOT APPROVED**. Do not download model weights, run inference, collect employee biometrics or use this candidate in a pilot until provenance and commercial rights are independently resolved and the full evaluation gate is passed.
