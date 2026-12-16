"""Manifest + trust anchor verification.

Two separate concerns:
  1. File integrity — every file listed in manifest.json must match its
     sha256 hash.
  2. Constitution identity — the trust anchor (WENDY_CONSTITUTION_HASH)
     is injected from a GitHub Secret at runtime. It is NOT read from
     the manifest, because a manifest cannot attest to its own trust
     root. Missing secret = hard failure, no fallback.
"""
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest() -> dict:
    manifest_path = ROOT / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"manifest.json not found at {manifest_path}")
    return json.loads(manifest_path.read_text())


def verify_repo(lineage_constitution_hash: str) -> tuple[bool, list[str]]:
    """Verify file hashes from manifest.json and confirm the trust anchor
    was supplied from outside the repo.
    """
    errors: list[str] = []

    # 1. Trust anchor must be present and non-empty. Its value comes from
    #    GitHub Secrets via the workflow env; it is never in the repo.
    if not lineage_constitution_hash or not lineage_constitution_hash.strip():
        errors.append(
            "constitution trust anchor missing "
            "(WENDY_CONSTITUTION_HASH secret not set)"
        )

    # 2. File integrity against manifest.json
    try:
        manifest = load_manifest()
    except Exception as exc:  # noqa: BLE001
        return False, errors + [f"manifest error: {exc}"]

    files = manifest.get("files", {})
    if not isinstance(files, dict) or not files:
        errors.append("manifest has no 'files' map")

    for rel, expected in files.items():
        p = ROOT / rel
        if not p.exists():
            errors.append(f"missing: {rel}")
            continue
        if sha256(p) != expected:
            errors.append(f"hash mismatch: {rel}")

    # 3. Manifest must NOT carry a constitution_hash field — that would
    #    be self-attestation, which is the failure mode this design
    #    prevents.
    if "constitution_hash" in manifest:
        errors.append(
            "manifest.json must not contain 'constitution_hash' "
            "(self-attestation forbidden — anchor lives in secret)"
        )

    return (len(errors) == 0, errors)
