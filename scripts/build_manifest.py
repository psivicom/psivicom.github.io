"""Build manifest.json for the repository root (add-only helper)."""
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {".git", "__pycache__", "node_modules"}
EXCLUDE_FILES = {"manifest.json"}


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(constitution_hash: str) -> pathlib.Path:
    files = {}
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        if any(part in EXCLUDE_DIRS for part in p.parts):
            continue
        if p.name in EXCLUDE_FILES:
            continue
        files[str(p.relative_to(ROOT))] = sha256(p)

    manifest = {
        "files": files,
        "constitution_hash": constitution_hash,
    }
    out = ROOT / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True))
    return out


if __name__ == "__main__":
    target = build("sha256:REPLACE_WITH_LINEAGE_HASH")
    print(f"wrote {target} ({sum(1 for _ in target.read_text().splitlines())} lines)")
