"""Persisted Escher counter — survives across workflow runs.

The halting counter (consecutive_below_eps) and epoch number must
persist across runs so the criterion can accumulate. This module
provides read/write for state/escher_state.json.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
ESCHER_STATE = STATE / "escher_state.json"


def load_state() -> dict:
    """Load persisted Escher counter state. Empty dict if none."""
    if not ESCHER_STATE.exists():
        return {}
    try:
        return json.loads(ESCHER_STATE.read_text())
    except Exception:  # noqa: BLE001
        return {}


def save_state(consecutive_below_eps: int = 0,
               epoch: int = 0,
               halted: bool = False) -> pathlib.Path:
    """Persist the Escher counter state."""
    STATE.mkdir(exist_ok=True)
    data = {
        "consecutive_below_eps": consecutive_below_eps,
        "epoch": epoch,
        "halted": halted,
    }
    ESCHER_STATE.write_text(json.dumps(data, indent=2))
    return ESCHER_STATE


def get_consecutive() -> int:
    """Read the persisted consecutive_below_eps counter."""
    return int(load_state().get("consecutive_below_eps", 0))


def get_epoch() -> int:
    return int(load_state().get("epoch", 0))


def is_halted() -> bool:
    return bool(load_state().get("halted", False))
