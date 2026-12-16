"""Signed attestation envelope — what travels between WENDY instances.

Signals are signed envelopes carrying lineage, constitution hash, replay
stability G, a goals hash, and an optional consent token. Verification
uses HMAC-SHA256 with a shared lineage key.
"""
import hashlib
import hmac
import json
import time


def _canonical(payload: dict) -> bytes:
    """Deterministic JSON encoding for signing/verification."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()


def sign(payload: dict, key: bytes) -> dict:
    """Return an envelope {payload, sig} signed with HMAC-SHA256."""
    sig = hmac.new(key, _canonical(payload), hashlib.sha256).hexdigest()
    return {"payload": payload, "sig": sig}


def verify(envelope: dict, key: bytes) -> bool:
    """Constant-time verification of a signed envelope."""
    try:
        payload = envelope["payload"]
        sig = envelope["sig"]
    except (KeyError, TypeError):
        return False
    expected = hmac.new(key, _canonical(payload), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig)


def attestation(
    lineage: str,
    const_hash: str,
    g: float,
    goals_hash: str,
    consent_token: str = "",
    schema_version: str = "1",
) -> dict:
    """Build a standard attestation payload."""
    return {
        "lineage": lineage,
        "constitution_hash": const_hash,
        "g": g,
        "goals_hash": goals_hash,
        "consent_token": consent_token,
        "schema_version": schema_version,
        "ts": int(time.time()),
    }
