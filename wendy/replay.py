"""Replay engine: G metric + checkpoint + trajectory log.

G = fraction of the last K decisions that replay reproduces.
Checkpoints are written atomically; trajectory is append-only.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "state"


def _ensure_state() -> None:
    STATE.mkdir(exist_ok=True)


def load_checkpoint() -> dict:
    """Load last checkpoint, or empty dict if none exists."""
    p = STATE / "checkpoint.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text())
    except Exception:  # noqa: BLE001
        return {}


def save_checkpoint(state: dict, sovereign_verified: bool = False) -> None:
    """Atomically write checkpoint (write temp, then replace).

    sovereign_verified marks a checkpoint written after a clean gate
    commit. The repair layer only restores to sovereign-verified
    checkpoints — never to a state WENDY hasn't authorized.
    """
    _ensure_state()
    state = dict(state)
    state["sovereign_verified"] = bool(sovereign_verified)
    target = STATE / "checkpoint.json"
    tmp = STATE / "checkpoint.json.tmp"
    tmp.write_text(json.dumps(state, indent=2))
    tmp.replace(target)


def append_trajectory(entry: dict) -> None:
    """Append one decision entry to the trajectory log."""
    _ensure_state()
    with (STATE / "trajectory.log").open("a") as f:
        f.write(json.dumps(entry) + "\n")


def compute_g(last_k: int = 50) -> float:
    """G = fraction of last K trajectory entries marked reproduced."""
    log = STATE / "trajectory.log"
    if not log.exists():
        return 1.0
    lines = log.read_text().splitlines()
    if not lines:
        return 1.0
    entries = []
    for line in lines[-last_k:]:
        try:
            entries.append(json.loads(line))
        except Exception:  # noqa: BLE001
            continue
    if not entries:
        return 1.0
    reproduced = sum(1 for e in entries if e.get("reproduced", False))
    return reproduced / len(entries)
