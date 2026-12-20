"""Safe recognition-to-kiosk outcome contract.

This is metadata only. It does not authorize or create attendance events.
"""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


AssessmentOutcome = Literal["PASS", "FAIL", "UNAVAILABLE"]
MatchOutcome = Literal["MATCH", "NO_MATCH", "UNAVAILABLE"]


class RecognitionOutcome(BaseModel):
    """Bounded result the kiosk may forward to the authoritative backend."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    contract_version: Literal["v1"] = "v1"
    request_id: UUID
    challenge_id: UUID
    employee_ref: str = Field(min_length=8, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
    match_outcome: MatchOutcome
    quality_outcome: AssessmentOutcome
    presentation_attack_outcome: AssessmentOutcome
    model_version: str | None = Field(default=None, min_length=1, max_length=64)

    @model_validator(mode="after")
    def require_safe_approval_conditions(self) -> "RecognitionOutcome":
        if self.match_outcome == "MATCH" and (
            self.quality_outcome != "PASS"
            or self.presentation_attack_outcome != "PASS"
            or self.model_version is None
        ):
            raise ValueError(
                "MATCH requires passing quality and presentation-attack assessments "
                "and an explicit model version"
            )
        if (
            self.match_outcome == "UNAVAILABLE"
            and self.quality_outcome == "PASS"
            and self.presentation_attack_outcome == "PASS"
        ):
            raise ValueError(
                "UNAVAILABLE must identify an unavailable assessment, not a completed pass"
            )
        return self
