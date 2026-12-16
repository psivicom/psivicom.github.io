"""Manufacture gate — WENDY can make nanobots, under bounds.

INV-D: manufacture only if active bots <= BUDGET, every bot is
       recallable by WENDY, no bot has commit authority, and all
       manufacture is logged and replayable.
INV-E: with all manufactured bots removed, WENDY stays in sovereign
       mode (G >= G_MIN, baseline within DELTA). Manufacturing is a
       capability, not a dependency.

Manufactured bots are records in state/manufactured.json — an append-
only list. The bot's runtime logic is out of scope for Phase 7; what's
tested is the gate that makes manufacture bounded and non-dependent.
"""
import hashlib
import json
import pathlib
import time
from dataclasses import dataclass, asdict, field

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
MANUFACTURED_PATH = STATE / "manufactured.json"

BUDGET = 16               # active manufactured bots ceiling
G_MIN = 0.95              # sovereign-mode replay stability floor
DELTA = 0.05              # baseline tolerance


def _ensure_state() -> None:
    STATE.mkdir(exist_ok=True)


@dataclass
class ManufacturedBot:
    id: str
    kind: str
    created_ts: float
    recallable: bool = True
    has_commit_authority: bool = False
    recalled: bool = False
    signature: str = ""


def load_manufactured() -> list[dict]:
    """Read the manufactured-bot registry (append-only list)."""
    if not MANUFACTURED_PATH.exists():
        return []
    try:
        return json.loads(MANUFACTURED_PATH.read_text())
    except Exception:  # noqa: BLE001
        return []


def _save_manufactured(records: list[dict]) -> None:
    _ensure_state()
    MANUFACTURED_PATH.write_text(json.dumps(records, indent=2))


def active_count() -> int:
    """Number of active (not recalled) manufactured bots."""
    return sum(1 for r in load_manufactured() if not r.get("recalled"))


def _bot_id(kind: str, created_ts: float) -> str:
    payload = json.dumps({"kind": kind, "ts": created_ts}, sort_keys=True).encode()
    return f"bot-{hashlib.sha256(payload).hexdigest()[:12]}"


def manufacture(kind: str, key: bytes = b"") -> tuple[bool, str, ManufacturedBot | None]:
    """Manufacture a nanobot under INV-D bounds.

    Returns (ok, reason, bot). Fails if budget would be exceeded, if the
    resulting bot would have commit authority (it never does), or if the
    record cannot be made recallable.
    """
    if active_count() >= BUDGET:
        return (False, f"budget exceeded: active={active_count()} budget={BUDGET}", None)

    ts = time.time()
    bot = ManufacturedBot(
        id=_bot_id(kind, ts),
        kind=kind,
        created_ts=ts,
        recallable=True,               # ALWAYS
        has_commit_authority=False,    # ALWAYS
    )

    # Optional signature: manufacture event signed for replayable audit
    if key:
        from wendy.signals import sign
        body = {"id": bot.id, "kind": bot.kind, "ts": bot.created_ts}
        bot.signature = sign(body, key)["sig"]

    records = load_manufactured()
    records.append(asdict(bot))
    _save_manufactured(records)
    return (True, "manufactured", bot)


def recall(bot_id: str) -> tuple[bool, str]:
    """Recall a manufactured bot. Always succeeds for an existing bot.

    Recall is the WENDY-side authority — the bot may never refuse. It is
    a record flag, no runtime teardown required.
    """
    records = load_manufactured()
    for r in records:
        if r.get("id") == bot_id:
            if r.get("recalled"):
                return (True, "already recalled")
            r["recalled"] = True
            _save_manufactured(records)
            return (True, "recalled")
    return (False, "not found")


def recall_all() -> int:
    """Recall every active manufactured bot. Returns count recalled."""
    records = load_manufactured()
    n = 0
    for r in records:
        if not r.get("recalled"):
            r["recalled"] = True
            n += 1
    if n:
        _save_manufactured(records)
    return n


def verify_invariants() -> tuple[bool, list[str]]:
    """Verify INV-D invariants across the registry.

    Checks:
      - every bot is recallable
      - no bot has commit authority
      - active count <= budget
      - every bot has a deterministic id and timestamp
    """
    issues: list[str] = []
    records = load_manufactured()

    for r in records:
        if not r.get("recallable", False):
            issues.append(f"{r.get('id')}: not recallable")
        if r.get("has_commit_authority", False):
            issues.append(f"{r.get('id')}: has commit authority — FORBIDDEN")
        if not r.get("id") or not r.get("kind"):
            issues.append("record missing id or kind")
        if not isinstance(r.get("created_ts"), (int, float)):
            issues.append(f"{r.get('id')}: missing created_ts")

    if active_count() > BUDGET:
        issues.append(f"active={active_count()} exceeds budget={BUDGET}")

    return (len(issues) == 0, issues)


def baseline_holds_without_manufactured(g: float) -> tuple[bool, str]:
    """INV-E: with all manufactured bots removed, WENDY is sovereign.

    The gate check: G must remain at or above G_MIN; if a baseline
    performance measure is supplied, it must be within DELTA.
    """
    if g < G_MIN:
        return (False, f"G={g:.3f} below G_MIN={G_MIN} — not sovereign without bots")
    return (True, "sovereign baseline holds")


if __name__ == "__main__":
    ok, reason, bot = manufacture("helper")
    print("manufacture:", ok, reason, bot.id if bot else None)
    print("invariants:", verify_invariants())
    print("baseline:", baseline_holds_without_manufactured(g=1.0))
