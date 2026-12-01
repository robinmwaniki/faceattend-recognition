# Service Boundary and Contract (Foundation)

## Responsibility
The recognition service will eventually perform bounded image-quality assessment, face detection, embedding generation, comparison and presentation-attack assessment. It does not enroll employees, authenticate kiosks, authorize attendance, set timestamps or create attendance records.

## Trust boundary
The Java backend remains authoritative. A recognition result is only an input to backend policy and must be authenticated, tied to a short-lived challenge and registered kiosk request, bound to an expiry, and rejected on replay or mismatch. A browser-supplied `faceMatched=true` is never trusted.

## Data handling
- No raw image upload endpoint is exposed by this foundation.
- No raw frames or embeddings are persisted or logged by default.
- Future image processing must be transient, bounded by content type/size/time limits, and clear temporary buffers/files on success and failure.
- Embeddings are sensitive biometric data and require encryption, strict access control, retention and deletion controls.
- No attendance database credentials or write capability belong in this service.

## Foundation endpoints
- `GET /health/live`: process liveness.
- `GET /health/ready`: service readiness and explicit recognition-disabled state.
- No recognition, enrollment, matching or liveness endpoint is enabled.

## Future request contract requirements
Every future recognition request must include a backend-issued request/challenge identifier, registered kiosk context, expiry, supported media metadata and strict size limits. Response fields must be versioned and include model/version, quality outcome, match outcome and liveness outcome separately. No raw image or embedding is returned to the browser.

## Error handling
Errors must be bounded and non-sensitive. Logs may include correlation identifiers and error classes, never image bytes, templates, secrets or employee biometric payloads.
