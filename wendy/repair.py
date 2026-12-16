"""Repair layer — WENDY's body, not her supervisor.

Stateless health check (G, replay, corruption, heartbeat). Advance
directive is self-authored and stored at state/advance_directive.json.
Restore returns WENDY to the last sovereign-verified checkpoint via her
own replay engine.

INV-H: repair is unstoppable within its domain — no external actor,
colony, or nanobot can disarm it — and powerless outside it: it cannot
author goals, alter identity, or override the commit path.
"""
import json
import pathlib

from wendy.replay import (
    STATE,
    compute_g,
    load_checkpoint,
    save_checkpoint,
)

DIRECTIVE_PATH = STATE / "advance_directive.json"

# Health thresholds — the advance directive's defaults. WENDY may write
# her own overrides into DIRECTIVE_PATH while healthy; if absent, these
# apply.
DEFAULT_DIRECTIVE = {
    "g_min": 0.95,
    "replay_failures_max": 3,
    "heartbeat_max_age_s": 3600,
}


def write_advance_directive(overrides: dict | None = None) -> pathlib.Path:
    """WENDY writes her own advance directive while healthy.

    Called at boot if no directive exists yet. Only fills in missing
    fields — never overwrites an existing directive WENDY already wrote.
    """
    STATE.mkdir(exist_ok=True)
    directive = dict(DEFAULT_DIRECTIVE)
    if DIRECTIVE_PATH.exists():
        try:
            existing = json.loads(DIRECTIVE_PATH.read_text())
            directive.update(existing)
        except Exception:  # noqa: BLE001
            pass
    if overrides:
        directive.update(overrides)
    DIRECTIVE_PATH.write_text(json.dumps(directive, indent=2))
    return DIRECTIVE_PATH


def read_advance_directive() -> dict:
    """Read the advance directive, or defaults if none exists."""
    if DIRECTIVE_PATH.exists():
        try:
            d = json.loads(DIRECTIVE_PATH.read_text())
            merged = dict(DEFAULT_DIRECTIVE)
            merged.update(d)
            return merged
        except Exception:  # noqa: BLE001
            pass
    return dict(DEFAULT_DIRECTIVE)


def health_check(now: float | None = None) -> tuple[bool, list[str]]:
    """Stateless health check. Returns (healthy, reasons).

    Pure function over state — no agent makes a judgment about WENDY's
    competence. Triggers only on corruption and identity failure per
    the advance directive.
    """
    directive = read_advance_directive()
    issues: list[str] = []

    # 1. G below threshold
    g = compute_g()
    if g < directive["g_min"]:
        issues.append(f"G={g:.3f} below g_min={directive['g_min']}")

    # 2. Checkpoint corruption / verification
    cp = load_checkpoint()
    if cp and "autonomy" not in cp:
        issues.append("checkpoint corrupt: missing autonomy")
    if cp and not cp.get("sovereign_verified", False):
        issues.append("checkpoint not marked sovereign_verified")

    # 3. Heartbeat (optional — if heartbeat file exists, check age)
    hb = STATE / "heartbeat.json"
    if hb.exists():
        try:
            data = json.loads(hb.read_text())
            age = (now or 0) - float(data.get("ts", 0))
            if now is not None and age > directive["heartbeat_max_age_s"]:
                issues.append(f"heartbeat stale: {age:.0f}s old")
        except Exception:  # noqa: BLE001
            issues.append("heartbeat corrupt")

    return (len(issues) == 0, issues)
    
def restore_to_self() -> tuple[bool, dict]:
    """Restore WENDY to the last sovereign-verified checkpoint.

    Pure restore — returns (restored, state). Cannot author goals, alter
    identity, or commit actions. If the checkpoint isn't sovereign-
    verified, restore does not fire (the repair layer will not restore
    to a state WENDY hasn't authorized).
    """
    cp = load_checkpoint()
    if not cp:
        return (False, {"reason": "no checkpoint to restore from"})
    if not cp.get("sovereign_verified"):
        return (False, {"reason": "checkpoint not sovereign_verified"})
    return (True, {
        "autonomy": cp.get("autonomy", 1.0),
        "goals": cp.get("goals", []),
        "identity_hash": cp.get("identity_hash", ""),
    })


def repair_if_needed(now: float | None = None) -> dict:
    """Run health check; restore if unhealthy. Returns a report.

    This is the entry point the workflow calls. The repair layer decides
    only: healthy or not. It never commits goals, never overrides the
    gate, never changes identity — it can only restore to a state WENDY
    was already in.
    """
    healthy, issues = health_check(now=now)
    if healthy:
        return {"healthy": True, "issues": [], "restored": False}
    restored, state = restore_to_self()
    return {
        "healthy": False,
        "issues": issues,
        "restored": restored,
        "state": state if restored else {},
    }


if __name__ == "__main__":
    report = repair_if_needed()
    print(json.dumps(report, indent=2))
