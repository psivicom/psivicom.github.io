"""Stigmergy field: append-only shared bus with TTL decay and compaction.

Trails (pheromones) are JSON lines with a kind, payload, timestamp, and
TTL. A trail is alive while now - ts < ttl. Compaction drops dead trails
so the log stays bounded. Every trail is an envelope that may be signed
with the lineage key via wendy.signals.
"""
import json
import pathlib
import time
from dataclasses import dataclass, asdict

from wendy.signals import sign, verify as verify_signal

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELD_DIR = ROOT / "state" / "stigmergy"
FIELD_LOG = FIELD_DIR / "field.log"

DEFAULT_TTL = 3600          # seconds
COMPACT_THRESHOLD = 2000    # compact when log exceeds this many lines


@dataclass
class Trail:
    kind: str               # "care" | "mission" | "attestation" | "outcome"
    payload: dict
    ts: float
    ttl: float = DEFAULT_TTL
    signature: str = ""     # optional HMAC signature (hex)

    def alive(self, now: float) -> bool:
        return (now - self.ts) < self.ttl

    def to_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True)


def _ensure() -> None:
    FIELD_DIR.mkdir(parents=True, exist_ok=True)


def leave(kind: str, payload: dict, ttl: float = DEFAULT_TTL,
          key: bytes = b"") -> Trail:
    """Append a trail to the field. Optionally sign the payload."""
    _ensure()
    body = {"kind": kind, "payload": payload, "ts": time.time(), "ttl": ttl}
    sig = ""
    if key:
        sig = sign(body, key)["sig"]
    trail = Trail(
        kind=kind, payload=payload, ts=body["ts"], ttl=ttl, signature=sig
    )
    with FIELD_LOG.open("a") as f:
        f.write(trail.to_json() + "\n")
    return trail


def read_all(now: float | None = None, include_dead: bool = False) -> list[Trail]:
    """Read trails from the field. Dead trails are filtered unless asked."""
    if not FIELD_LOG.exists():
        return []
    now = time.time() if now is None else now
    out: list[Trail] = []
    for line in FIELD_LOG.read_text().splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            t = Trail(**{k: d.get(k) for k in
                         ("kind", "payload", "ts", "ttl", "signature")})
        except Exception:  # noqa: BLE001
            continue
        if include_dead or t.alive(now):
            out.append(t)
    return out


def read_kind(kind: str, now: float | None = None) -> list[Trail]:
    """Convenience: alive trails of one kind."""
    return [t for t in read_all(now) if t.kind == kind]


def verify_trail(trail: Trail, key: bytes) -> bool:
    """Verify a signed trail against the lineage key."""
    if not trail.signature:
        return False
    body = {"kind": trail.kind, "payload": trail.payload,
            "ts": trail.ts, "ttl": trail.ttl}
    return verify_signal({"payload": body, "sig": trail.signature}, key)


def compact(now: float | None = None) -> int:
    """Rewrite the log keeping only alive trails. Returns kept count."""
    if not FIELD_LOG.exists():
        return 0
    now = time.time() if now is None else now
    kept = [t for t in read_all(now=now, include_dead=False)]
    _ensure()
    tmp = FIELD_LOG.with_suffix(".log.tmp")
    with tmp.open("w") as f:
        for t in kept:
            f.write(t.to_json() + "\n")
    tmp.replace(FIELD_LOG)
    return len(kept)


def maybe_compact(now: float | None = None) -> int:
    """Compact only if the log has grown past the threshold."""
    if not FIELD_LOG.exists():
        return 0
    n = sum(1 for _ in FIELD_LOG.open())
    if n >= COMPACT_THRESHOLD:
        return compact(now=now)
    return n
