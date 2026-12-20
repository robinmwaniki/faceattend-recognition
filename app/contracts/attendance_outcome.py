"""Safe recognition-to-kiosk outcome contract.

This is metadata only. It does not authorize or create attendance events.
"""

from datetime import datetime, timedelta
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


AssessmentOutcome = Literal["PASS", "FAIL", "UNAVAILABLE"]
MatchOutcome = Literal["MATCH", "NO_MATCH", "UNAVAILABLE"]


class RecognitionOutcome(BaseModel):
    """Bounded result the kiosk may forward to the authoritative backend."""

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    contract_version: Literal["1"] = Field(default="1", alias="contractVersion")
    request_id: UUID = Field(alias="requestId")
    challenge_id: UUID = Field(alias="challengeId")
    employee_reference: str = Field(
        min_length=8,
        max_length=128,
        pattern=r"^[A-Za-z0-9._:-]+$",
        alias="employeeReference",
    )
    match_outcome: MatchOutcome = Field(alias="match")
    quality_outcome: AssessmentOutcome = Field(alias="quality")
    presentation_attack_outcome: AssessmentOutcome = Field(alias="liveness")
    model_version: str | None = Field(
        default=None, min_length=1, max_length=64, alias="modelVersion"
    )
    issued_at: datetime = Field(alias="issuedAt")
    expires_at: datetime = Field(alias="expiresAt")

    @model_validator(mode="after")
    def require_safe_approval_conditions(self) -> "RecognitionOutcome":
        if (
            self.issued_at.tzinfo is None
            or self.issued_at.utcoffset() != timedelta(0)
            or self.expires_at.tzinfo is None
            or self.expires_at.utcoffset() != timedelta(0)
        ):
            raise ValueError("issuedAt and expiresAt must be timezone-aware UTC instants")
        if (
            self.expires_at <= self.issued_at
            or self.expires_at > self.issued_at + timedelta(seconds=60)
        ):
            raise ValueError("assertion expiry must be after issue time and within 60 seconds")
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
