import base64
import json
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app.config import Settings
from app.contracts.attendance_outcome import RecognitionOutcome
from app.security.attendance_signing import (
    ChallengeVerificationError,
    RecognitionAssertionError,
    SigningConfigurationError,
    VerifiedAttendanceChallenge,
    sign_recognition_assertion,
    verify_backend_challenge,
)

CHALLENGE_KEY_ID = "backend-challenge-test"
ASSERTION_KEY_ID = "recognition-assertion-test"
APPROVED_MODEL = "approved-model-v1"
NOW = datetime(2026, 12, 20, 16, 0, 0, tzinfo=UTC)


def _private_key_der(key: Ed25519PrivateKey) -> str:
    value = key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return base64.b64encode(value).decode("ascii")


def _public_key_der(key: Ed25519PrivateKey) -> str:
    value = key.public_key().public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return base64.b64encode(value).decode("ascii")


def _encode_segment(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _decode_segment(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + ("=" * (-len(value) % 4)))


def _settings(
    challenge_private_key: Ed25519PrivateKey,
    recognition_private_key: Ed25519PrivateKey,
) -> Settings:
    return Settings(
        attendance_challenge_public_key=_public_key_der(challenge_private_key),
        attendance_challenge_key_id=CHALLENGE_KEY_ID,
        recognition_assertion_private_key=_private_key_der(recognition_private_key),
        recognition_assertion_key_id=ASSERTION_KEY_ID,
        recognition_allowed_model_versions=APPROVED_MODEL,
    )


def _challenge_token(
    private_key: Ed25519PrivateKey,
    *,
    challenge_id: UUID,
    employee_reference: UUID,
    kiosk_id: UUID,
    action: str = "CHECK_IN",
    issued_at: int | None = None,
    expires_at: int | None = None,
    key_id: str = CHALLENGE_KEY_ID,
    audience: str = "faceattend-recognition",
) -> str:
    issued = int(NOW.timestamp()) - 1 if issued_at is None else issued_at
    expires = int(NOW.timestamp()) + 20 if expires_at is None else expires_at
    header = {"alg": "EdDSA", "typ": "JWT", "kid": key_id}
    claims = {
        "iss": "faceattend-backend",
        "aud": audience,
        "sub": str(employee_reference),
        "jti": str(challenge_id),
        "kiosk": str(kiosk_id),
        "action": action,
        "iat": issued,
        "exp": expires,
        "ver": "1",
    }
    encoded_header = _encode_segment(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    encoded_claims = _encode_segment(json.dumps(claims, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{encoded_header}.{encoded_claims}".encode("ascii")
    signature = private_key.sign(signing_input)
    return f"{encoded_header}.{encoded_claims}.{_encode_segment(signature)}"


def _signed_raw_payload_token(
    private_key: Ed25519PrivateKey,
    payload: bytes,
) -> str:
    header = json.dumps(
        {"alg": "EdDSA", "typ": "JWT", "kid": CHALLENGE_KEY_ID},
        separators=(",", ":"),
    ).encode("utf-8")
    encoded_header = _encode_segment(header)
    encoded_payload = _encode_segment(payload)
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    signature = private_key.sign(signing_input)
    return f"{encoded_header}.{encoded_payload}.{_encode_segment(signature)}"


def _outcome(
    challenge: VerifiedAttendanceChallenge,
    *,
    match: str = "MATCH",
    model_version: str | None = APPROVED_MODEL,
    issued_at: datetime = NOW,
    expires_at: datetime = NOW + timedelta(seconds=20),
) -> RecognitionOutcome:
    return RecognitionOutcome.model_validate(
        {
            "contract_version": "1",
            "request_id": str(uuid4()),
            "challenge_id": str(challenge.challenge_id),
            "employee_reference": str(challenge.employee_reference),
            "match_outcome": match,
            "quality_outcome": "PASS",
            "presentation_attack_outcome": "PASS",
            "model_version": model_version,
            "issued_at": issued_at.isoformat().replace("+00:00", "Z"),
            "expires_at": expires_at.isoformat().replace("+00:00", "Z"),
        }
    )


def _verified_challenge() -> VerifiedAttendanceChallenge:
    return VerifiedAttendanceChallenge(
        challenge_id=UUID("7e98d6a4-fd56-45dc-b9ec-11e4d74a9a15"),
        employee_reference=UUID("4b2f59e6-83bd-4a65-b7d4-27f7c83b78b4"),
        kiosk_id=UUID("a31c59c8-8f91-4f5c-ae50-c27c27dd8c8a"),
        action="CHECK_IN",
        issued_at=NOW - timedelta(seconds=1),
        expires_at=NOW + timedelta(seconds=20),
    )


def test_verifies_backend_signed_challenge_and_binds_request_context() -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()
    token = _challenge_token(
        backend_key,
        challenge_id=challenge.challenge_id,
        employee_reference=challenge.employee_reference,
        kiosk_id=challenge.kiosk_id,
    )

    verified = verify_backend_challenge(
        token,
        expected_kiosk_id=challenge.kiosk_id,
        expected_action="CHECK_IN",
        settings=settings,
        now=NOW,
    )

    assert verified == challenge


def test_rejects_tampered_challenge_signature_and_mismatched_context() -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()
    token = _challenge_token(
        backend_key,
        challenge_id=challenge.challenge_id,
        employee_reference=challenge.employee_reference,
        kiosk_id=challenge.kiosk_id,
    )
    header, payload, signature = token.split(".")
    tampered_signature = ("A" if signature[0] != "A" else "B") + signature[1:]
    tampered = f"{header}.{payload}.{tampered_signature}"

    with pytest.raises(ChallengeVerificationError):
        verify_backend_challenge(
            tampered,
            expected_kiosk_id=challenge.kiosk_id,
            expected_action="CHECK_IN",
            settings=settings,
            now=NOW,
        )
    with pytest.raises(ChallengeVerificationError):
        verify_backend_challenge(
            token,
            expected_kiosk_id=uuid4(),
            expected_action="CHECK_IN",
            settings=settings,
            now=NOW,
        )


@pytest.mark.parametrize(
    "token_options",
    [
        {"audience": "another-service"},
        {"action": "CHECK_OUT"},
        {"expires_at": int(NOW.timestamp()) - 1},
        {"issued_at": int(NOW.timestamp()) - 40, "expires_at": int(NOW.timestamp()) - 10},
        {"key_id": "unknown-key"},
    ],
)
def test_rejects_expired_wrong_audience_action_or_key_challenges(token_options) -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()
    token = _challenge_token(
        backend_key,
        challenge_id=challenge.challenge_id,
        employee_reference=challenge.employee_reference,
        kiosk_id=challenge.kiosk_id,
        **token_options,
    )

    with pytest.raises(ChallengeVerificationError):
        verify_backend_challenge(
            token,
            expected_kiosk_id=challenge.kiosk_id,
            expected_action="CHECK_IN",
            settings=settings,
            now=NOW,
        )


def test_signs_only_approved_match_for_the_verified_challenge() -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()
    outcome = _outcome(challenge)

    token = sign_recognition_assertion(outcome, challenge, settings=settings, now=NOW)

    encoded_header, encoded_payload, encoded_signature = token.split(".")
    header = json.loads(_decode_segment(encoded_header))
    payload = json.loads(_decode_segment(encoded_payload))
    recognition_key.public_key().verify(
        _decode_segment(encoded_signature),
        f"{encoded_header}.{encoded_payload}".encode("ascii"),
    )
    assert header == {"alg": "EdDSA", "typ": "JWT", "kid": ASSERTION_KEY_ID}
    assert set(payload) == {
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
    assert payload["employeeReference"] == str(challenge.employee_reference)
    assert payload["issuedAt"].endswith("Z")
    assert payload["expiresAt"].endswith("Z")
    assert payload["match"] == "MATCH"


def test_refuses_non_match_unapproved_model_and_challenge_mismatch() -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()

    with pytest.raises(RecognitionAssertionError):
        sign_recognition_assertion(
            _outcome(challenge, match="NO_MATCH"), challenge, settings=settings, now=NOW
        )
    with pytest.raises(RecognitionAssertionError):
        sign_recognition_assertion(
            _outcome(challenge, model_version="unapproved-model"),
            challenge,
            settings=settings,
            now=NOW,
        )
    other_challenge = VerifiedAttendanceChallenge(
        challenge_id=uuid4(),
        employee_reference=challenge.employee_reference,
        kiosk_id=challenge.kiosk_id,
        action=challenge.action,
        issued_at=challenge.issued_at,
        expires_at=challenge.expires_at,
    )
    with pytest.raises(RecognitionAssertionError):
        sign_recognition_assertion(_outcome(challenge), other_challenge, settings=settings, now=NOW)
    with pytest.raises(RecognitionAssertionError):
        sign_recognition_assertion(
            _outcome(challenge, expires_at=NOW + timedelta(seconds=21)),
            challenge,
            settings=settings,
            now=NOW,
        )


def test_signing_fails_closed_when_keys_or_model_allowlist_are_missing() -> None:
    challenge = _verified_challenge()
    outcome = _outcome(challenge)
    with pytest.raises(SigningConfigurationError):
        sign_recognition_assertion(outcome, challenge, settings=Settings(_env_file=None), now=NOW)


def test_rejects_duplicate_claim_members_even_with_a_valid_signature() -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()
    valid_token = _challenge_token(
        backend_key,
        challenge_id=challenge.challenge_id,
        employee_reference=challenge.employee_reference,
        kiosk_id=challenge.kiosk_id,
    )
    claims = json.loads(_decode_segment(valid_token.split(".")[1]))
    raw_claims = (
        json.dumps(claims, separators=(",", ":"))
        .replace('"iss":', '"iss":"attacker-controlled","iss":', 1)
        .encode("utf-8")
    )
    token = _signed_raw_payload_token(backend_key, raw_claims)

    with pytest.raises(ChallengeVerificationError):
        verify_backend_challenge(
            token,
            expected_kiosk_id=challenge.kiosk_id,
            expected_action="CHECK_IN",
            settings=settings,
            now=NOW,
        )


@pytest.mark.parametrize(
    "payload",
    [
        b"[]",
        b'{"iss":"faceattend-backend","iss":"faceattend-backend"}',
    ],
)
def test_rejects_non_object_or_duplicate_claim_json(payload: bytes) -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()
    token = _signed_raw_payload_token(backend_key, payload)

    with pytest.raises(ChallengeVerificationError):
        verify_backend_challenge(
            token,
            expected_kiosk_id=challenge.kiosk_id,
            expected_action="CHECK_IN",
            settings=settings,
            now=NOW,
        )


def test_rejects_boolean_and_excessively_future_challenge_timestamps() -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()
    invalid_tokens = (
        _challenge_token(
            backend_key,
            challenge_id=challenge.challenge_id,
            employee_reference=challenge.employee_reference,
            kiosk_id=challenge.kiosk_id,
            issued_at=True,
        ),
        _challenge_token(
            backend_key,
            challenge_id=challenge.challenge_id,
            employee_reference=challenge.employee_reference,
            kiosk_id=challenge.kiosk_id,
            issued_at=int(NOW.timestamp()) + 31,
            expires_at=int(NOW.timestamp()) + 50,
        ),
    )

    for token in invalid_tokens:
        with pytest.raises(ChallengeVerificationError):
            verify_backend_challenge(
                token,
                expected_kiosk_id=challenge.kiosk_id,
                expected_action="CHECK_IN",
                settings=settings,
                now=NOW,
            )


def test_rejects_oversized_compact_challenge_before_decoding() -> None:
    backend_key = Ed25519PrivateKey.generate()
    recognition_key = Ed25519PrivateKey.generate()
    settings = _settings(backend_key, recognition_key)
    challenge = _verified_challenge()

    with pytest.raises(ChallengeVerificationError):
        verify_backend_challenge(
            "a" * 4097,
            expected_kiosk_id=challenge.kiosk_id,
            expected_action="CHECK_IN",
            settings=settings,
            now=NOW,
        )
