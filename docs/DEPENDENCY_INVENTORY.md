# Dependency and Licence Inventory

This is the initial direct-dependency inventory for the service foundation. Exact resolved versions and transitive dependency licences must be captured from the generated `uv.lock` and reviewed before release.

| Package | Role | Constraint | Licence review |
|---|---|---:|---|
| FastAPI | HTTP API framework | >=0.115,<1.0 | Verify resolved distribution metadata |
| Pydantic Settings | Environment-backed configuration | >=2.7,<3.0 | Verify resolved distribution metadata |
| Uvicorn | ASGI server | >=0.34,<1.0 | Verify resolved distribution metadata |
| HTTPX | Test client transport | >=0.28,<1.0 | Verify resolved distribution metadata |
| pytest | Test runner | >=8.3,<9.0 | Verify resolved distribution metadata |
| Ruff | Lint and format tooling | >=0.9,<1.0 | Verify resolved distribution metadata |

## Current status

- No face-recognition model, pretrained weights, OpenCV distribution or model runtime is included.
- No third-party biometric dataset is included.
- Exact package versions and transitive dependency tree are not yet locked; generate and commit `uv.lock` as part of reproducible build/CI setup.
- Before production use, generate an SBOM from the locked environment and review all direct and transitive licences, vulnerabilities and provenance.
- Any licence ambiguity or commercial-use restriction must be resolved before deployment. Do not infer a model's licence from the framework licence.
