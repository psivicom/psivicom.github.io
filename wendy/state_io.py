"""State I/O — canonical persistence for WENDY across runs.

Every state file lives under state/. This module provides:
  - canonical paths for each state file
  - a state manifest that records what existed at last checkpoint
  - a restore-from-artifact check (does the restored state match?)

The workflow restores the previous run's state/ directory from the
wendy-state artifact before WENDY boots. This module confirms the
restored state is intact and reports its provenance.
"""
import json
import pathlib
from dataclasses import dataclass, asdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "state"

# Canonical state files
CHECKPOINT = STATE / "checkpoint.json"
TRAJECTORY = STATE / "trajectory.log"
LINEAGE = STATE / "lineage.json"
MANUFACTURED = STATE / "manufactured.json"
ADVANCE_DIRECTIVE = STATE / "advance_directive.json"
STIGMERGY_DIR = STATE / "stigmergy"
STIGMERGY_LOG = STIGMERGY_DIR / "field.log"
ESCHER_STATE = STATE / "escher_state.json"

# All files that constitute WENDY's persistent state
STATE_FILES = [
    CHECKPOINT,
    TRAJECTORY,
    LINEAGE,
    MANUFACTURED,
    ADVANCE_DIRECTIVE,
    STIGMERGY_LOG,
    STATE / "escher_state.json",
]

@dataclass
class StateProvenance:
    """Where the current state came from and whether it's intact."""
    run_id: str
    restored_from: str        # "fresh" | "artifact:<id>" | "manual"
    files_present: list[str]
    files_missing: list[str]
    state_manifest_hash: str
    consistent: bool

def _hash_file(path: pathlib.Path) -> str:
    import hashlib
    if not path.exists():
        return ""
    return hashlib.sha256(path.read_bytes()).hexdigest()

def compute_state_manifest_hash() -> str:
    """Hash of all state files' hashes — a single fingerprint of state."""
    import hashlib
    parts = []
    for f in STATE_FILES:
        if f.exists():
            parts.append(f"{f.relative_to(STATE)}:{_hash_file(f)}")
    combined = "\n".join(sorted(parts)).encode()
    return hashlib.sha256(combined).hexdigest()

def inspect_state(run_id: str = "unknown",
                  restored_from: str = "fresh") -> StateProvenance:
    """Inspect current state and return provenance info."""
    files_present = [str(f.relative_to(STATE)) for f in STATE_FILES if f.exists()]
    files_missing = [str(f.relative_to(STATE)) for f in STATE_FILES if not f.exists()]
    # Consistent if either all files present, or all missing (fresh start)
    consistent = (len(files_present) == 0) or (len(files_missing) == 0)
    return StateProvenance(
        run_id=run_id,
        restored_from=restored_from,
        files_present=files_present,
        files_missing=files_missing,
        state_manifest_hash=compute_state_manifest_hash(),
        consistent=consistent,
    )

def write_state_provenance(prov: StateProvenance) -> pathlib.Path:
    """Record the provenance of this run's state."""
    STATE.mkdir(exist_ok=True)
    out = STATE / "provenance.json"
    out.write_text(json.dumps(asdict(prov), indent=2))
    return out

def read_state_provenance() -> dict:
    """Read the provenance record from this or a previous run."""
    p = STATE / "provenance.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text())
    except Exception:  # noqa: BLE001
        return {}

def state_is_fresh() -> bool:
    """True if state/ is empty (first run) or has no persisted files."""
    return not any(f.exists() for f in STATE_FILES)

if __name__ == "__main__":
    prov = inspect_state()
    print(json.dumps(asdict(prov), indent=2))
