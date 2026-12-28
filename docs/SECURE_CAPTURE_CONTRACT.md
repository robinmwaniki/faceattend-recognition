# Secure kiosk capture and recognition request contract

**Status:** Design contract only. No image-upload, quality-assessment or recognition endpoint is enabled by this change.

## Responsibility split

- The React kiosk runtime owns camera permission prompts and image capture UX.
- The Java backend authenticates the registered kiosk and issues a short-lived signed challenge bound to kiosk, employee reference, attendance action, contract version and expiry.
- The recognition service verifies the backend-issued challenge, enforces image and request bounds, performs only approved processing, and returns a signed bounded assertion to the kiosk runtime.
- The kiosk runtime forwards that assertion to the Java backend. The backend verifies it and remains authoritative for attendance state, identity, authorization and timestamps.
- The recognition service never authenticates as a kiosk, receives attendance database credentials, writes attendance events or sends notifications.

## Camera capture requirements

1. Request camera permission only after an explicit user action and only in a secure browser context.
2. Use the minimum camera capability needed for the approved capture workflow. Do not enable background capture or capture when the kiosk is idle.
3. Stop every media track immediately after capture, on cancellation, on component unmount and on any error.
4. Keep captured frame data in transient memory only. Do not put image bytes, data URLs, object URLs, embeddings or challenge tokens in local storage, session storage, IndexedDB, URLs, analytics, console output or application logs.
5. Do not display raw camera frames in error reports or telemetry. Log only correlation IDs, bounded error classes and non-biometric operational metadata.
6. Enforce a strict client-side capture size/type limit for user experience, but treat it only as defense in depth. The recognition service must independently validate the actual content type, decoded format, dimensions and byte length.
7. Reject unsupported, malformed, truncated, oversized or decompression-bomb-like images before expensive processing. Apply request-body, decode-time and processing-time limits.
8. Clear references and temporary buffers on success and failure. If temporary files become unavoidable, use restricted ephemeral storage and guaranteed cleanup paths.
9. Do not queue biometric images for offline retries. When the backend challenge expires or a request fails, discard the frame and require a new authorized capture.
10. Do not accept image payloads until the model, licence, privacy review, retention/deletion controls, security review and performance evidence are approved.

## Metadata-only request contract (implemented foundation)

The current `ImageQualityRequest` accepts metadata only; it is not an upload endpoint
and must not be treated as proof that bytes have been received or inspected.

- `content_type` is restricted to `image/jpeg` or `image/png`.
- `content_length` must be a strict integer greater than zero and no greater
  than 5,000,000 bytes. Booleans, floats and numeric strings are rejected.
- `capture_id` is an opaque 8–128 character identifier restricted to ASCII
  letters, digits, dot, underscore, colon and hyphen; whitespace and path/query
  delimiters are rejected.
- Unknown fields, including raw image bytes, are rejected.

These checks validate declared metadata only. They do not validate an actual
HTTP body, decoded image format, dimensions, pixel count or decompression cost.
A future upload implementation must enforce those limits on the actual stream
and decoded content on the server, independently of client declarations.

## Backend-signed challenge

The recognition service accepts only a challenge envelope signed by the backend. The exact compact JWS format and key distribution are to be agreed with the backend contract.

Required claims:

| Claim | Requirement |
|---|---|
| `iss` | Configured backend issuer |
| `aud` | This recognition service |
| `sub` | Opaque employee reference, not name/email |
| `jti` | Unique challenge identifier |
| `kiosk` | Opaque registered kiosk reference |
| `action` | `CHECK_IN` or `CHECK_OUT` |
| `iat` / `exp` | Backend issue time and short expiry |
| `ver` | Supported contract version |

The service must pin allowed signing algorithms and trusted key IDs, reject `none` and algorithm substitution, validate issuer/audience/expiry/version, and reject duplicate challenge IDs. It must not trust kiosk-supplied identity or action fields that conflict with the signed claims.

## Recognition assertion

When recognition is enabled, return a compact signed assertion to the kiosk runtime containing only:

- challenge ID and contract version;
- approved model and weights version identifier;
- bounded quality outcome;
- bounded match outcome;
- bounded presentation-attack/liveness outcome;
- issue and expiry instants;
- a unique assertion ID.

The signature must bind all claims. The backend verifies the signature using a pinned recognition-service public key and independently checks challenge binding, expiry, one-time use and employee/kiosk state. The kiosk must not be able to edit a result or turn a failure into a pass.

No raw image, embedding, biometric template, similarity score or internal model tensor is returned to the browser or included in the signed assertion. If numerical scores are required for a future policy, their disclosure and storage must be separately justified and approved.

## Validation and failure behavior

- Accept only explicitly supported media types. Validate the decoded file format rather than trusting the HTTP header or filename.
- Enforce a documented maximum request size (the foundation metadata contract currently caps the declared image length at 5 MB; actual byte-stream enforcement must match or be stricter).
- Validate image dimensions, pixel count and decode resource consumption before inference.
- Enforce bounded concurrency and processing time. Do not let untrusted requests create unbounded worker queues.
- A missing/invalid/expired challenge, replay, malformed image, unsupported media type, size violation, decode error, timeout, unavailable model or failed quality/liveness/match decision must not produce an approval assertion.
- Return stable, non-sensitive errors with a correlation ID. Never echo the payload, challenge token or biometric data.
- Do not retain images or embeddings for debugging. Any future exception requires documented legal basis, explicit retention/deletion controls and privacy approval.

## Required tests before enabling capture

- Client tests for permission denied, unavailable camera, no camera device, device disconnect, user cancellation, component unmount and media-track cleanup.
- Recognition tests for invalid signature, unknown key ID, disallowed algorithm, wrong issuer/audience, expired challenge, unsupported version and replay.
- Image tests for supported and unsupported formats, MIME/decoded-format mismatch, empty/truncated/oversized files, extreme dimensions and malformed payloads.
- Tests proving no raw payload or embedding is written to logs, error responses, browser storage or persistent service storage.
- Timeout, concurrency-limit and dependency-unavailable tests that fail closed.
- Hardware tests on the actual kiosk camera, browser and operating-system combination before pilot approval.

## Enablement gate

This document does not enable camera capture or image processing. Before implementation, align the challenge/assertion claims and signing-key rotation procedure with the backend contract, approve the exact model and licence, complete privacy/security reviews, and record measured device performance. Until then, the recognition service remains disabled and the kiosk UI must continue to show that attendance is unavailable.


## Current runtime route guard

The current service exposes health endpoints only. Automated tests assert that
`POST /v1/capture`, `POST /v1/recognize`, `POST /v1/embeddings` and
`POST /v1/liveness` remain unavailable. These negative route tests are an
intentional safety gate, not a placeholder implementation. A future endpoint
must not be added until the enablement gate above is satisfied and its own
authorization, request-body validation, retention, audit and failure tests are
reviewed.
