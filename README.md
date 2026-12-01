# FaceAttend Recognition Service

A separate Python service responsible for face capture processing, face detection, biometric template generation, face matching and presentation-attack/liveness checks for FaceAttend.

## Planned stack

- Python
- OpenCV
- A model/runtime selected only after accuracy, security, hardware and commercial licensing review
- HTTP service contract to be agreed with the backend

## Security and privacy principles

- Facial recognition identifies a person; kiosk device authentication separately establishes that an attendance request came from an authorized kiosk.
- Liveness detection must be evaluated against photo, screen replay and video presentation attacks.
- Recognition thresholds must be validated using representative testing and measured false-acceptance and false-rejection rates.
- Raw camera footage must not be retained by default.
- Biometric templates require encryption, strict access control, retention limits and verified deletion.
- Do not use real employee biometric data in development or tests without an approved lawful basis and safeguards.

## Model selection gate

No recognition model is selected yet. Before adoption, review commercial-use licensing, model provenance, supported hardware, accuracy, bias/performance across relevant populations, liveness capabilities and operational cost.

## Repository status

Foundation work has not started. The service boundary, data format, threat model, privacy controls and model licensing must be reviewed before implementation.

## Development

The `develop` branch is the integration branch. `main` is the production/release branch. Feature branches should reference a GitHub issue and target `develop`.

Do not commit secrets, real employee data, biometric samples or production credentials.
