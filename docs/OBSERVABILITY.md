# Recognition service structured observability

## Log format and correlation

The recognition service writes JSON records to standard output. Each application log record includes UTC timestamp, level, logger, message and the current `correlation_id` context. Request middleware accepts the same bounded safe-character correlation ID format as the backend; missing or invalid values are replaced with a server-generated UUID. The response returns the normalized value in `X-Correlation-ID`.

The middleware stores the identifier in a Python `ContextVar` for the request lifetime and resets it in a `finally` block, including when downstream request handling raises. This prevents correlation data from leaking between concurrent requests.

## Privacy controls

Do not log authorization headers, tokens, signing keys, camera frames, face images, embeddings, biometric templates, matching scores, employee personal data or raw request/response bodies. Error records include the exception type, not arbitrary exception text or traceback payload. The service currently logs startup/shutdown and sanitized unhandled-error events.

## Health and readiness

- `/health/live` reports process liveness.
- `/health/ready` reports that the service process is ready while explicitly returning `recognition.enabled=false` and `disabled_pending_model_approval`.
- A successful readiness probe must never be interpreted as approval to enable inference.

## Collection and retention

The service writes to stdout. The hosting platform or external collector must provide transport encryption, storage encryption, access control, retention, deletion and alert routing. These controls are not provisioned by this repository. Verify them in each environment before production use.

Cross-service propagation, centralized collection, retention and alert delivery must be validated with the backend operational owner. The recognition service does not write attendance records or send SMTP notifications.
