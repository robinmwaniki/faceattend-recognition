# FaceAttend Recognition Service

Python service foundation for the FaceAttend kiosk attendance platform.

## Stack
- Python 3.12
- FastAPI and Pydantic Settings
- pytest and Ruff

## Current foundation
- Liveness and readiness endpoints.
- Correlation ID response header.
- Typed, bounded metadata contracts and protocol interfaces for future recognition components.
- Ed25519 backend challenge verification and bounded recognition assertion signing utilities; not connected to an inference endpoint.
- Explicit disabled state until a model is reviewed and approved.
- No image upload, face matching, liveness decision, biometric persistence or attendance write endpoint.

## Local development
Install Python 3.12 and [uv](https://docs.astral.sh/uv/), then run:

```bash
uv sync --group dev
uv run uvicorn app.main:app --reload
```

Health endpoints:
- `GET http://localhost:8000/health/live`
- `GET http://localhost:8000/health/ready`

## Quality checks
```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

## Service boundary

```mermaid
flowchart TD
    BACKEND[FaceAttend backend] -->|Authenticated bounded request| API[FastAPI service]
    API --> VALIDATE[Validate request contract]
    VALIDATE --> STATUS[Current disabled recognition capability]
    STATUS --> RESPONSE[Typed bounded response]
    RESPONSE --> BACKEND
    API --> HEALTH[Health / readiness endpoints]
    API -. no attendance writes .-> DB[(No attendance database)]
```

This repository currently provides service health and typed protocol foundations only. It does not accept camera images, run face matching, make liveness decisions, persist biometric data or write attendance records.

## Model approval gate
No pretrained model or weights are bundled or selected. Read [Model Evaluation](docs/MODEL_EVALUATION.md) before proposing a model. Commercial licensing, provenance, accuracy, demographic performance, spoof resistance, hardware performance and privacy controls must be evidenced and reviewed first.

## Security boundary
The backend authenticates registered kiosks and remains the authority for employee identity, authorization, timestamps and attendance records. This service must never write attendance data. Raw frames and embeddings are not logged or persisted by default. No real employee biometric data may be used in tests without prior approval and safeguards.

## Development
`develop` is the integration branch; `main` is the release branch. Feature branches reference GitHub issues and target `develop`. CI runs on every branch push, and a separate required check rejects non-`feature/*` source branches targeting `develop`. See [branch policy](docs/BRANCH_POLICY.md).

See [the attendance outcome contract](docs/ATTENDANCE_OUTCOME_CONTRACT.md) for the signed challenge/assertion profile.

The service propagates backend `X-Correlation-ID` UUIDs for cross-service request tracing; see [SERVICE_CONTRACT.md](docs/SERVICE_CONTRACT.md).
