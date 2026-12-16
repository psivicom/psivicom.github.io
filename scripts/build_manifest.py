# scripts/build_manifest.py  (add-only, new file)
import hashlib, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
files = {}
for p in ROOT.rglob("*"):
    if p.is_file() and ".git" not in p.parts and "manifest.json" not in p.name:
        files[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
(ROOT / "manifest.json").write_text(json.dumps({
    "files": files,
    "constitution_hash": "sha256:REPLACE_WITH_LINEAGE_HASH"
}, indent=2))
