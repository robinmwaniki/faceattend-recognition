# Claude Code Instructions — FaceAttend Recognition Service

## Project role

This repository contains the Python recognition-service foundation for FaceAttend. It supports a kiosk-only attendance platform for one company at one physical location, with 500+ employees and multiple registered kiosks.

This service is a bounded recognition component, not the attendance system of record. The backend remains authoritative for kiosk authentication, employee identity, authorization, attendance policy, timestamps, and attendance records.

Before substantial work, read:
- `README.md`
- `docs/MODEL_EVALUATION.md`
- Relevant architecture, security, privacy, and API contract documentation in the backend repository

## Technology and commands

- Python 3.12 (project constraint: `>=3.12,<3.13`)
- FastAPI
- Pydantic Settings
- Uvicorn
- uv for dependency and environment management
- pytest and Ruff

Install development dependencies:

```bash
uv sync --group dev
```

Run the service:

```bash
uv run uvicorn app.main:app --reload
```

Run quality checks:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

CI additionally scans the dependency tree with OSV and audits installed dependencies with pip-audit. Do not claim tests or security scans passed unless you ran them or verified CI.

## Architecture and service boundaries

- Keep HTTP routing, configuration, domain contracts, and recognition implementations separated according to the existing project structure.
- Use typed Pydantic contracts and explicit validation for all untrusted input.
- Keep readiness and liveness semantics distinct. A process that is alive but not configured for recognition must not report recognition capability as ready.
- Preserve the explicit disabled state until a recognition pipeline has been reviewed and approved.
- This service may evaluate image quality, face detection, matching, and presentation-attack/liveness signals only after the corresponding design and model approval gates are satisfied.
- This service must never create, update, or delete attendance records. Return bounded, authenticated evidence to the backend; the backend validates it and makes the final attendance decision.
- Recognition results must be bound to the originating registered kiosk, backend-issued request/challenge, and short validity window. Reject stale, replayed, malformed, or unauthenticated requests.
- Do not let this service authenticate kiosk identity on behalf of the backend.

## Biometric data and privacy

- Do not log raw frames, face images, embeddings, templates, or biometric payloads.
- Do not persist raw images or biometric templates by default. Prefer transient processing and explicit data minimization.
- Never place real employee biometric data in fixtures, snapshots, notebooks, test assets, issue comments, or CI artifacts.
- Use synthetic or approved test data. Any use of real biometric data requires explicit authorization, safeguards, and documented legal/privacy review.
- Do not add enrollment, retention, export, or deletion workflows without an approved design covering access control, encryption, retention periods, deletion, audit, and data-subject rights.
- Treat Kenyan Data Protection Act / ODPC review, a DPIA, lawful-basis assessment, transparency, an alternative attendance arrangement, and processor/hosting review as production gates.

## Model and algorithm approval

- No model, pretrained weights, or recognition threshold is approved by default.
- Read `docs/MODEL_EVALUATION.md` before proposing or integrating a model.
- Evidence must cover provenance, commercial licensing, supported hardware, latency/throughput, accuracy, false-accept and false-reject rates, demographic performance, lighting/pose conditions, spoof resistance, and operational monitoring.
- Evaluate presentation-attack detection against realistic attack scenarios; do not describe liveness as perfect or infallible.
- Do not download, commit, bundle, or deploy model weights without an explicit approval covering licence, provenance, security, storage, and distribution.
- Do not tune thresholds to optimize a single aggregate accuracy metric while hiding subgroup or failure-mode performance.

## Engineering conventions

- Keep dependencies minimal and bounded in `pyproject.toml`; evaluate security advisories and licences before adding packages.
- Use Ruff's configured lint and formatting rules (100-character line length, Python 3.12 target).
- Write deterministic unit tests for contracts, validation, failure modes, expiry, replay handling, and disabled-state behavior.
- Mock external model/runtime boundaries in ordinary unit tests. Add hardware/model integration tests only when the environment and test data are explicitly available and approved.
- Avoid blocking CPU/GPU inference on the async event loop; use an explicitly designed execution strategy when inference is introduced.
- Never swallow exceptions or return a positive recognition result on failure.

## Engineering workflow

- `main` is the release branch; `develop` is the integration branch.
- Create issue-scoped branches such as `feature/issue-<number>-<description>` from `develop`.
- Open focused pull requests into `develop`; include tests and documentation for behavior changes.
- Do not commit directly to `main` or `develop`, force-push shared branches, or bypass required checks.
- Run Ruff lint, Ruff format check, pytest, and dependency/security checks relevant to the change.
- Review diffs and CI artifacts for secrets, biometric data, model weights, and generated files.
- A missing CI check is not a passing check. Do not merge with failing or pending required checks.

## Scope discipline

Do not choose a model, declare a liveness method sufficient, assume hardware acceleration, or enable live biometric processing without approved evidence and an explicit issue/decision. If a safety, privacy, model, or API requirement is unclear, stop and ask for clarification.
