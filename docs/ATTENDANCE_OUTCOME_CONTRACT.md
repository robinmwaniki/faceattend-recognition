# Recognition Outcome Contract for the Kiosk Runtime

**Status:** Bounded schema plus Ed25519 challenge-verification/assertion-signing utilities. Recognition remains disabled; this does not enable camera capture, model inference endpoints or attendance writes.

## Purpose and authority

The recognition service returns a bounded recognition outcome to the trusted kiosk runtime. The kiosk may forward that result with the backend-issued challenge to the Java backend. The backend independently authenticates the registered kiosk, validates challenge binding and freshness, applies employee and attendance policy, and creates the immutable attendance event.

A `MATCH` is only a recognition result. It is **not** attendance authorization and must never be treated by the kiosk as permission to write attendance directly.

## Response fields

| Field | Meaning |
|---|---|
| `contract_version` | Fixed schema version (`1`), serialized as `contractVersion`. |
| `request_id` | Correlation/request UUID for tracing (`requestId`). |
| `challenge_id` | Backend-issued challenge UUID (`challengeId`); binds the result to one authorized request. |
| `employee_reference` | Backend-generated employee UUID carried by the signed challenge (`employeeReference`), never a name or email. |
| `match_outcome` | `MATCH`, `NO_MATCH` or `UNAVAILABLE` (`match`). |
| `quality_outcome` | `PASS`, `FAIL` or `UNAVAILABLE` (`quality`). |
| `presentation_attack_outcome` | `PASS`, `FAIL` or `UNAVAILABLE` (`liveness`). |
| `model_version` | Bounded approved model/weights identifier (`modelVersion`); absent while unavailable. |
| `issued_at` / `expires_at` | UTC assertion validity instants (`issuedAt` / `expiresAt`); expiry must be after issue time and no more than 60 seconds later. |

The schema rejects unknown fields, is immutable after validation, validates UUID identifiers and bounds the model version, and rejects a `MATCH` unless quality and presentation-attack assessments pass and a model version is present. JSON aliases (`contractVersion`, `requestId`, `challengeId`, `employeeReference`, `match`, `quality`, `liveness`, `modelVersion`) align with the backend assertion contract.

## Explicit exclusions

The response never contains face images, image bytes, embeddings, biometric templates, similarity/confidence scores, model tensors, credentials, kiosk secrets or attendance timestamps. The recognition service does not authenticate as a kiosk, set authoritative timestamps, call attendance-write endpoints, persist attendance, or send notifications.

## Failure and retry behavior

Malformed, expired, replayed or mismatched challenges; unavailable model; failed quality or presentation-attack checks; and processing errors must fail closed. An unavailable result is not an approval. The kiosk must discard transient image data and obtain a new backend challenge rather than queueing biometric images for offline retry. The backend's idempotency and one-time challenge rules remain authoritative for attendance retries.

## Implemented signing boundary

The recognition repository now provides cryptographic utilities; no HTTP recognition endpoint or model inference is enabled.

1. The trusted kiosk runtime obtains a 30-second challenge from the backend and forwards the compact challenge JWS to the recognition service.
2. `verify_backend_challenge` verifies the Ed25519 signature and exact JWS header/claim sets, pins `kid`, checks `iss=faceattend-backend`, `aud=faceattend-recognition`, `ver=1`, expiry, the authenticated kiosk UUID and the expected action. It returns the employee UUID from the signed `sub` claim; the caller must never accept an employee ID from the kiosk request body.
3. Only after a verified challenge and an approved model outcome does `sign_recognition_assertion` sign a compact JWS. It refuses non-MATCH outcomes, failed quality/liveness, unapproved model versions, expired challenges or mismatched employee/challenge IDs.
4. The assertion header is exactly `alg=EdDSA`, `typ=JWT`, `kid`. The payload contains exactly the ten response fields in this document. UTC timestamps are serialized with a `Z` suffix and assertion validity is at most 60 seconds.
5. The kiosk forwards the signed assertion and challenge ID to the backend. The backend verifies the recognition signature and allowlisted model version, consumes the one-time challenge and alone creates the attendance event.

### Key configuration

All key values are Base64-encoded DER. The backend challenge public key is SubjectPublicKeyInfo; the recognition assertion private key is PKCS#8. Matching key IDs must be configured in both services.

Recognition deployment variables (the service uses the `FACEATTEND_` prefix):

- `FACEATTEND_ATTENDANCE_CHALLENGE_PUBLIC_KEY`
- `FACEATTEND_ATTENDANCE_CHALLENGE_KEY_ID`
- `FACEATTEND_RECOGNITION_ASSERTION_PRIVATE_KEY`
- `FACEATTEND_RECOGNITION_ASSERTION_KEY_ID`
- `FACEATTEND_RECOGNITION_ALLOWED_MODEL_VERSIONS`

Backend deployment variables:

- `ATTENDANCE_CHALLENGE_PRIVATE_KEY`
- `ATTENDANCE_CHALLENGE_KEY_ID`
- `RECOGNITION_ASSERTION_PUBLIC_KEY`
- `RECOGNITION_ASSERTION_KEY_ID`
- `RECOGNITION_ALLOWED_MODEL_VERSIONS`

Do not commit key material. The current implementation pins one active key ID in each direction and does not support overlapping keys; coordinate rotation after all outstanding 30-second challenges and 60-second assertions have expired. Do not provision keys or an approved model allowlist until model, licence, privacy, security and performance approvals are complete.

The recognition service does not call the backend, write attendance, assign timestamps, authenticate kiosks or send notifications. No biometric data is included in the signed assertion.
