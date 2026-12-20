# Recognition Outcome Contract for the Kiosk Runtime

**Status:** Contract/schema only. Recognition remains disabled; this does not enable camera capture, model inference, signing or attendance writes.

## Purpose and authority

The recognition service returns a bounded recognition outcome to the trusted kiosk runtime. The kiosk may forward that result with the backend-issued challenge to the Java backend. The backend independently authenticates the registered kiosk, validates challenge binding and freshness, applies employee and attendance policy, and creates the immutable attendance event.

A `MATCH` is only a recognition result. It is **not** attendance authorization and must never be treated by the kiosk as permission to write attendance directly.

## Response fields

| Field | Meaning |
|---|---|
| `contract_version` | Fixed schema version (`1`), serialized as `contractVersion`. |
| `request_id` | Correlation/request UUID for tracing (`requestId`). |
| `challenge_id` | Backend-issued challenge UUID (`challengeId`); binds the result to one authorized request. |
| `employee_ref` | Opaque employee reference carried by the backend challenge (`employeeReference`), never a name or email. |
| `match_outcome` | `MATCH`, `NO_MATCH` or `UNAVAILABLE` (`match`). |
| `quality_outcome` | `PASS`, `FAIL` or `UNAVAILABLE` (`quality`). |
| `presentation_attack_outcome` | `PASS`, `FAIL` or `UNAVAILABLE` (`liveness`). |
| `model_version` | Bounded approved model/weights identifier (`modelVersion`); absent while unavailable. |
| `issued_at` / `expires_at` | UTC assertion validity instants (`issuedAt` / `expiresAt`); expiry must be after issue time and no more than 60 seconds later. |

The schema rejects unknown fields, is immutable after validation, bounds opaque identifiers and model version, and rejects a `MATCH` unless quality and presentation-attack assessments pass and a model version is present. JSON aliases (`contractVersion`, `requestId`, `challengeId`, `employeeReference`, `match`, `quality`, `liveness`, `modelVersion`) align with the backend assertion contract.

## Explicit exclusions

The response never contains face images, image bytes, embeddings, biometric templates, similarity/confidence scores, model tensors, credentials, kiosk secrets or attendance timestamps. The recognition service does not authenticate as a kiosk, set authoritative timestamps, call attendance-write endpoints, persist attendance, or send notifications.

## Failure and retry behavior

Malformed, expired, replayed or mismatched challenges; unavailable model; failed quality or presentation-attack checks; and processing errors must fail closed. An unavailable result is not an approval. The kiosk must discard transient image data and obtain a new backend challenge rather than queueing biometric images for offline retry. The backend's idempotency and one-time challenge rules remain authoritative for attendance retries.

## Signing integration

This schema defines payload fields only. It does not implement cryptographic signing or key management. Before enabling recognition, align the exact compact JWS envelope, issuer/audience, key IDs, algorithm allowlist, rotation and verification procedure with the backend contract in faceattend-backend#40 and the secure capture design. The backend must verify the signed assertion and challenge binding before recording an event.
