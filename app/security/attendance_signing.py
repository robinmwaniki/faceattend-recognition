"""Verify backend attendance challenges and sign bounded recognition assertions.

This module does not perform image processing or write attendance records.
"""

from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal
from uuid import UUID

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from app.config import Settings, get_settings
from app.contracts.attendance_outcome import RecognitionOutcome

BACKEND_ISSUER = "faceattend-backend"
RECOGNITION_AUDIENCE = "faceattend-recognition"
CONTRACT_VERSION = "1"
MAX_CHALLENGE_LIFETIME = timedelta(seconds=30)
MAX_ASSERTION_LIFETIME = timedelta(seconds=60)
MAX_FUTURE_SKEW = timedelta(seconds=30)
MAX_COMPACT_TOKEN_LENGTH = 4096

_CHALLENGE_HEADER_FIELDS = {"alg", "typ", "kid"}
_CHALLENGE_CLAIM_FIELDS = {
    "iss",
    "aud",
    "sub",
    "jti",
    "kiosk",
    "action",
    "iat",
    "exp",
    "ver",
}
_ASSERTION_HEADER_FIELDS = {"alg", "typ", "kid"}
_ASSERTION_FIELDS = {
    "contractVersion",
    "requestId",
    "challengeId",
    "employeeReference",
    "modelVersion",
    "quality",
    "match",
    "liveness",
    "issuedAt",
    "expiresAt",
}


class SigningConfigurationError(RuntimeError):
    """Raised when signing keys or model allowlist configuration is incomplete."""


class ChallengeVerificationError(ValueError):
    """Raised when a backend-issued challenge is invalid or mismatched."""


class RecognitionAssertionError(ValueError):
    """Raised when a recognition outcome cannot be safely signed."""


@dataclass(frozen=True)
class VerifiedAttendanceChallenge:
    challenge_id: UUID
    employee_reference: UUID
    kiosk_id: UUID
    action: Literal["CHECK_IN", "CHECK_OUT"]
    issued_at: datetime
    expires_at: datetime


def verify_backend_challenge(
    compact_token: str,
    *,
    expected_kiosk_id: UUID,
    expected_employee_reference: UUID,
    expected_action: Literal["CHECK_IN", "CHECK_OUT"],
    settings: Settings | None = None,
    now: datetime | None = None,
) -> VerifiedAttendanceChallenge:
    """Verify the backend EdDSA JWS and bind it to the current kiosk/employee/action."""
    config = settings or get_settings()
    if not config.attendance_challenge_public_key or not config.attendance_challenge_key_id:
        raise SigningConfigurationError("Backend challenge verification is not configured")

    try:
        header, claims, signing_input, signature = _decode_compact_jws(compact_token)
        if set(header) != _CHALLENGE_HEADER_FIELDS:
            raise ChallengeVerificationError("Challenge header fields are invalid")
        if (
            header.get("alg") != "EdDSA"
            or header.get("typ") != "JWT"
            or header.get("kid") != config.attendance_challenge_key_id
        ):
            raise ChallengeVerificationError("Challenge signing key or algorithm is invalid")
        if set(claims) != _CHALLENGE_CLAIM_FIELDS:
            raise ChallengeVerificationError("Challenge claims are invalid")

        public_key = _load_ed25519_public_key(config.attendance_challenge_public_key)
        public_key.verify(signature, signing_input)

        if (
            claims.get("iss") != BACKEND_ISSUER
            or claims.get("aud") != RECOGNITION_AUDIENCE
            or claims.get("ver") != CONTRACT_VERSION
            or claims.get("action") not in {"CHECK_IN", "CHECK_OUT"}
            or not isinstance(claims.get("sub"), str)
            or not isinstance(claims.get("jti"), str)
            or not isinstance(claims.get("kiosk"), str)
            or not _is_integer_timestamp(claims.get("iat"))
            or not _is_integer_timestamp(claims.get("exp"))
        ):
            raise ChallengeVerificationError("Challenge claims are invalid")

        employee_reference = UUID(claims["sub"])
        challenge_id = UUID(claims["jti"])
        kiosk_id = UUID(claims["kiosk"])
        issued_at = datetime.fromtimestamp(claims["iat"], tz=timezone.utc)
        expires_at = datetime.fromtimestamp(claims["exp"], tz=timezone.utc)
        current_time = _utc_now(now)

        if (
            expires_at <= issued_at
            or expires_at - issued_at > MAX_CHALLENGE_LIFETIME
            or expires_at <= current_time
            or issued_at > current_time + MAX_FUTURE_SKEW
        ):
            raise ChallengeVerificationError("Challenge is expired or outside its validity window")
        if (
            kiosk_id != expected_kiosk_id
            or employee_reference != expected_employee_reference
            or claims["action"] != expected_action
        ):
            raise ChallengeVerificationError("Challenge does not match the current request")

        return VerifiedAttendanceChallenge(
            challenge_id=challenge_id,
            employee_reference=employee_reference,
            kiosk_id=kiosk_id,
            action=claims["action"],
            issued_at=issued_at,
            expires_at=expires_at,
        )
    except SigningConfigurationError:
        raise
    except ChallengeVerificationError:
        raise
    except (InvalidSignature, ValueError, TypeError, KeyError, UnicodeError, json.JSONDecodeError):
        raise ChallengeVerificationError("Backend challenge verification failed") from None


def sign_recognition_assertion(
    outcome: RecognitionOutcome,
    challenge: VerifiedAttendanceChallenge,
    *,
    settings: Settings | None = None,
    now: datetime | None = None,
) -> str:
    """Sign a MATCH outcome only after its verified challenge and model are approved."""
    config = settings or get_settings()
    if (
        not config.recognition_assertion_private_key
        or not config.recognition_assertion_key_id
        or not config.allowed_model_versions
    ):
        raise SigningConfigurationError("Recognition assertion signing is not configured")

    current_time = _utc_now(now)
    if (
        outcome.match_outcome != "MATCH"
        or outcome.quality_outcome != "PASS"
        or outcome.presentation_attack_outcome != "PASS"
        or not outcome.model_version
        or outcome.model_version not in config.allowed_model_versions
    ):
        raise RecognitionAssertionError("Recognition outcome is not approved for attendance")
    if (
        outcome.challenge_id != challenge.challenge_id
        or outcome.employee_reference != challenge.employee_reference
        or outcome.issued_at < challenge.issued_at
        or outcome.issued_at > challenge.expires_at
        or challenge.expires_at <= current_time
        or outcome.issued_at > current_time + MAX_FUTURE_SKEW
        or outcome.expires_at <= current_time
        or outcome.expires_at <= outcome.issued_at
        or outcome.expires_at - outcome.issued_at > MAX_ASSERTION_LIFETIME
    ):
        raise RecognitionAssertionError("Recognition outcome is not bound to a live challenge")

    try:
        private_key = _load_ed25519_private_key(config.recognition_assertion_private_key)
        payload = outcome.model_dump(mode="json", by_alias=True)
        payload["issuedAt"] = _format_utc(outcome.issued_at)
        payload["expiresAt"] = _format_utc(outcome.expires_at)
        if set(payload) != _ASSERTION_FIELDS:
            raise RecognitionAssertionError("Recognition assertion fields are invalid")
        header = {
            "alg": "EdDSA",
            "typ": "JWT",
            "kid": config.recognition_assertion_key_id,
        }
        encoded_header = _encode_segment(_compact_json(header))
        encoded_payload = _encode_segment(_compact_json(payload))
        signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
        signature = private_key.sign(signing_input)
        return f"{encoded_header}.{encoded_payload}.{_encode_segment(signature)}"
    except SigningConfigurationError:
        raise
    except RecognitionAssertionError:
        raise
    except (ValueError, TypeError, UnicodeError):
        raise SigningConfigurationError("Recognition assertion signing key is invalid") from None


def _decode_compact_jws(
    token: str,
) -> tuple[dict[str, object], dict[str, object], bytes, bytes]:
    if (
        not isinstance(token, str)
        or not token
        or len(token) > MAX_COMPACT_TOKEN_LENGTH
        or any(character.isspace() for character in token)
    ):
        raise ChallengeVerificationError("Challenge token is invalid")
    parts = token.split(".")
    if len(parts) != 3:
        raise ChallengeVerificationError("Challenge token is invalid")
    header_bytes = _decode_segment(parts[0])
    payload_bytes = _decode_segment(parts[1])
    signature = _decode_segment(parts[2])
    header = _load_json_object(header_bytes)
    claims = _load_json_object(payload_bytes)
    signing_input = f"{parts[0]}.{parts[1]}".encode("ascii")
    return header, claims, signing_input, signature


def _decode_segment(value: str) -> bytes:
    if not value or re.fullmatch(r"[A-Za-z0-9_-]+", value) is None:
        raise ValueError("Invalid base64url segment")
    padded = value + ("=" * (-len(value) % 4))
    return base64.b64decode(padded, altchars=b"-_", validate=True)


def _load_json_object(value: bytes) -> dict[str, object]:
    def reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, item in pairs:
            if key in result:
                raise ValueError("Duplicate JSON field")
            result[key] = item
        return result

    decoded = json.loads(value.decode("utf-8"), object_pairs_hook=reject_duplicate_keys)
    if not isinstance(decoded, dict):
        raise ValueError("JWS segment must be a JSON object")
    return decoded


def _load_ed25519_public_key(encoded_key: str) -> Ed25519PublicKey:
    try:
        key_bytes = base64.b64decode(encoded_key, validate=True)
        key = serialization.load_der_public_key(key_bytes)
    except (ValueError, TypeError):
        raise SigningConfigurationError("Backend challenge public key is invalid") from None
    if not isinstance(key, Ed25519PublicKey):
        raise SigningConfigurationError("Backend challenge key must be Ed25519")
    return key


def _load_ed25519_private_key(encoded_key: str) -> Ed25519PrivateKey:
    try:
        key_bytes = base64.b64decode(encoded_key, validate=True)
        key = serialization.load_der_private_key(key_bytes, password=None)
    except (ValueError, TypeError):
        raise SigningConfigurationError("Recognition assertion private key is invalid") from None
    if not isinstance(key, Ed25519PrivateKey):
        raise SigningConfigurationError("Recognition assertion key must be Ed25519")
    return key


def _is_integer_timestamp(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _utc_now(value: datetime | None) -> datetime:
    current = value or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() != timedelta(0):
        raise ValueError("Current time must be timezone-aware UTC")
    return current.astimezone(timezone.utc)


def _format_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def _compact_json(value: dict[str, object]) -> bytes:
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def _encode_segment(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")
