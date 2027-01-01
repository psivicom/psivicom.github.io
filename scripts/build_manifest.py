"""Build manifest.json for the repository root.

Generates sha256 file hashes only. The constitution hash is NOT stored
here — it lives in the GitHub Secret WENDY_CONSTITUTION_HASH, outside
the repo, as the trust anchor. This manifest attests to file integrity
only.
"""
import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {".git", "__pycache__", "node_modules"}
EXCLUDE_FILES = {"manifest.json", ".wendy_manifest.gmi"}

def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build() -> pathlib.Path:
    files = {}
    output = subprocess.run(
        [
            "git",
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
        ],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    )

    for raw_path in output.stdout.split(b"\0"):
        if not raw_path:
            continue
        rel = pathlib.Path(raw_path.decode("utf-8"))
        p = ROOT / rel
        if not p.is_file():
            continue
        if any(part in EXCLUDE_DIRS for part in p.parts):
            continue
        if p.name in EXCLUDE_FILES:
            continue
        files[str(p.relative_to(ROOT))] = sha256(p)

    manifest = {"files": files}
    out = ROOT / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True))
    return out


if __name__ == "__main__":
    target = build()
    count = len(json.loads(target.read_text())["files"])
    print(f"wrote {target} ({count} file hashes)")
