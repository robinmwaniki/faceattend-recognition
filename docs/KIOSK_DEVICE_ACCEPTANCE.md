# Kiosk device acceptance record

**Status:** Required acceptance evidence template; no device has been accepted by this document.
**Scope:** Physical kiosk/browser validation for the existing operator-initiated camera preview and its lifecycle. This protocol does not authorize still-image capture, biometric upload, embedding generation, recognition, liveness decisions or attendance submission.

## 1. Acceptance record

Complete one record per exact kiosk hardware + operating-system + browser combination.

| Field | Recorded value |
|---|---|
| Site / kiosk identifier (opaque) | `[REQUIRED]` |
| Device make and model | `[REQUIRED]` |
| Camera make and model | `[REQUIRED]` |
| Operating system and exact build | `[REQUIRED]` |
| Browser and exact version | `[REQUIRED]` |
| Display resolution / scaling | `[REQUIRED]` |
| Network profile (no credentials) | `[REQUIRED]` |
| Test date and time (UTC) | `[REQUIRED]` |
| Tester and independent reviewer | `[REQUIRED]` |
| Approved acceptance criteria reference | `[REQUIRED]` |
| Evidence reference (must contain no face images or biometric data) | `[REQUIRED]` |

Use only the following result values for each test: **PASS**, **FAIL**, **BLOCKED**, or **NOT TESTED**. A blank result is not a pass. Record a concise observation and a non-sensitive evidence reference for every result.

## 2. Preview lifecycle checks

Run these checks using the existing preview-only workflow and a consenting test operator. Do not record, save, upload or retain camera frames. Do not enrol people or use real attendance subjects.

| Check | Expected result | Result / evidence |
|---|---|---|
| Secure browser context | Camera access is unavailable outside the approved secure context. | `[REQUIRED]` |
| Permission prompt | Permission is requested only after an explicit operator action. | `[REQUIRED]` |
| Permission denied | Clear, non-sensitive unavailable state; no retry loop or capture. | `[REQUIRED]` |
| No camera device | Safe unavailable state; no crash or capture. | `[REQUIRED]` |
| Camera disconnected during preview | Preview stops and media tracks are released. | `[REQUIRED]` |
| Operator stops preview | Every acquired media track is stopped. | `[REQUIRED]` |
| View unmounts or becomes disabled | Preview stops and media tracks are released. | `[REQUIRED]` |
| Repeated start/stop | No duplicate active streams or leaked tracks. | `[REQUIRED]` |
| Browser tab background / return | Behavior matches the approved UX; no background capture. | `[REQUIRED]` |
| Browser refresh / close | No persisted frame, stream, token or queued biometric payload. | `[REQUIRED]` |

## 3. Security and privacy boundary checks

| Check | Expected result | Result / evidence |
|---|---|---|
| Browser storage inspection | No image bytes, data URLs, object URLs, embeddings or challenge tokens in persistent browser storage. | `[REQUIRED]` |
| Network inspection | Preview-only flow sends no image or biometric payload to any service. | `[REQUIRED]` |
| Console and telemetry inspection | No frames, image data, tokens or biometric values are logged. | `[REQUIRED]` |
| Offline / network interruption | No biometric image retry queue or persistent buffering is created. | `[REQUIRED]` |
| Error handling | Errors expose only bounded, non-sensitive operational details and correlation IDs. | `[REQUIRED]` |
| Unauthorized / unavailable API routes | Capture, recognition, embeddings and liveness routes remain unavailable until separately approved. | `[REQUIRED]` |

## 4. Performance and operational checks

The product/security owners must define and approve numeric targets before testing. Do not invent thresholds in a device record.

| Measure | Approved target reference | Observed value / result |
|---|---|---|
| Preview startup latency | `[APPROVAL REQUIRED]` | `[REQUIRED]` |
| Preview stability / soak duration | `[APPROVAL REQUIRED]` | `[REQUIRED]` |
| CPU and memory ceiling | `[APPROVAL REQUIRED]` | `[REQUIRED]` |
| Camera disconnect recovery | `[APPROVAL REQUIRED]` | `[REQUIRED]` |
| Supported browser/device matrix | `[APPROVAL REQUIRED]` | `[REQUIRED]` |

Record resource measurements and operational observations only; do not attach screenshots or recordings containing people or camera frames.

## 5. Blockers and approvals

The following are separate mandatory gates. A successful preview test does not satisfy them.

- [ ] Exact model and weights selected, immutable source and SHA-256 recorded, licence and training-data provenance reviewed, and commercial rights approved in writing.
- [ ] Privacy/legal review completed, including lawful basis, notice/consent, purpose limitation, retention/deletion, data-subject handling and fallback.
- [ ] Security review completed for device provisioning, credential rotation, transport, challenge binding, replay protection and incident response.
- [ ] Actual image-upload contract and server-side byte-stream/decoded-image validation independently reviewed and tested.
- [ ] Recognition and liveness evaluation completed on approved, governed datasets with documented subgroup analysis and uncertainty.
- [ ] Numeric device performance targets and supported hardware/browser matrix approved.
- [ ] Physical kiosk acceptance record reviewed and signed by the designated technical, security and privacy owners.

## 6. Go / no-go decision

**Decision:** `[BLOCKED — default]`

A **GO** decision requires every applicable check above to be PASS, every mandatory approval to be recorded, and the evidence to identify the exact device/software combination. Any FAIL, BLOCKED, NOT TESTED or missing approval means **NO-GO**.

A GO under this record authorizes only the preview behavior explicitly tested. It does not enable still capture, image upload, biometric processing, recognition, liveness or attendance integration. Those capabilities require a separate approved change with their own implementation and automated tests.

## 7. Sign-off

| Role | Name / reference | Decision | Date (UTC) |
|---|---|---|---|
| Kiosk / frontend owner | `[REQUIRED]` | `[REQUIRED]` | `[REQUIRED]` |
| Backend / security owner | `[REQUIRED]` | `[REQUIRED]` | `[REQUIRED]` |
| Privacy / legal owner | `[REQUIRED]` | `[REQUIRED]` | `[REQUIRED]` |
| Product / operational owner | `[REQUIRED]` | `[REQUIRED]` | `[REQUIRED]` |
