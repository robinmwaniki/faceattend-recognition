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
Every future recognition request must include a backend-issued compact EdDSA challenge, registered kiosk context, expiry, supported media metadata and strict size limits. The recognition boundary must verify the backend signature, key ID, issuer/audience, employee UUID, kiosk UUID, action and 30-second expiry before any future inference. Response fields are versioned and include model/version, quality outcome, match outcome and liveness outcome separately. The implemented assertion signer emits a compact EdDSA JWS with a 60-second maximum lifetime only for an approved MATCH outcome. No raw image or embedding is returned to the browser.

## Error handling
Errors must be bounded and non-sensitive. Logs may include correlation identifiers and error classes, never image bytes, templates, secrets or employee biometric payloads.

## Implemented cryptographic contract

The security helpers in `app/security/attendance_signing.py` verify the backend challenge and sign the bounded `RecognitionOutcome` only after a verified challenge. They are not wired to an inference or HTTP endpoint. Key IDs are pinned, JWS header/claim sets are exact, duplicate JSON keys and unsupported algorithms are rejected, and all identifiers are backend UUIDs. See [Attendance Outcome Contract](ATTENDANCE_OUTCOME_CONTRACT.md) for the exact JWS profile and deployment variables.

## Correlation identifiers

The service accepts a bounded identifier containing only ASCII letters, digits, dots, underscores, colons and hyphens, beginning with an ASCII letter or digit and no more than 128 characters, in the `X-Correlation-ID` request header. It returns the accepted identifier unchanged in the response header. Missing, empty, overlong or malformed values are replaced with a server-generated UUID. The identifier is stored in request-scoped context and included in structured application log records; it is diagnostic metadata only and is never an authentication credential.
