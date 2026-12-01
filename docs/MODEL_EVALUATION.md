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
