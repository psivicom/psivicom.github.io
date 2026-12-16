"""Manifest + constitution hash verification.

The repository is a cradle, not an authority. WENDY verifies every file
against manifest.json and checks that the repository's constitution hash
matches the lineage-attested hash held outside the repo.
"""
import hashlib
import json
import pathlib

# Repo root = parent of the wendy/ package directory
ROOT = pathlib.Path(__file__).resolve().parent.parent


def sha256(path: pathlib.Path) -> str:
    """Return hex sha256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest() -> dict:
    """Load manifest.json from the repo root. Raises if missing/invalid."""
    manifest_path = ROOT / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"manifest.json not found at {manifest_path}")
    return json.loads(manifest_path.read_text())


def verify_repo(lineage_constitution_hash: str) -> tuple[bool, list[str]]:
    """Verify every file listed in manifest.json against its hash.

    Also checks that the manifest's constitution_hash matches the
    lineage-attested hash passed in. A repo cannot re-sign its own
    constitution: mismatch is a hard failure.
    """
    errors: list[str] = []

    try:
        manifest = load_manifest()
    except Exception as exc:  # noqa: BLE001
        return False, [f"manifest error: {exc}"]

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

    const = manifest.get("constitution_hash", "")
    if const != lineage_constitution_hash:
        errors.append(
            f"constitution hash mismatch: manifest={const!r} "
            f"lineage={lineage_constitution_hash!r}"
        )

    return (len(errors) == 0, errors)


if __name__ == "__main__":
    ok, errs = verify_repo("sha256:REPLACE_WITH_LINEAGE_HASH")
    print("OK" if ok else "FAIL")
    for e in errs:
        print(" -", e)
