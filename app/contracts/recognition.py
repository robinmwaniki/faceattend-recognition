"""Versioned internal contracts. No model implementation is enabled in this foundation."""

from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field


class ImageQualityRequest(BaseModel):
    """Metadata contract only; raw image bytes are deliberately not accepted here."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)

    content_type: Literal["image/jpeg", "image/png"]
    content_length: int = Field(strict=True, gt=0, le=5_000_000)
    capture_id: str = Field(
        min_length=8,
        max_length=128,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$",
    )


class QualityAssessment(BaseModel):
    accepted: bool
    reasons: list[str] = Field(default_factory=list)


class RecognitionUnavailable(BaseModel):
    status: Literal["disabled"] = "disabled"
    reason: str = "A model has not been approved and configured."


class ImageQualityChecker(Protocol):
    def assess(self, request: ImageQualityRequest) -> QualityAssessment: ...


class FaceDetector(Protocol):
    def detect(self, image_bytes: bytes) -> object: ...


class EmbeddingGenerator(Protocol):
    def generate(self, face: object) -> object: ...


class FaceMatcher(Protocol):
    def match(self, probe: object, enrolled_templates: list[object]) -> object: ...


class PresentationAttackDetector(Protocol):
    def assess(self, image_bytes: bytes) -> object: ...
