"""Commit gate: limbic reweight -> INV-A/B/C -> commit or reject-and-log.

Kindness is load-bearing: the limbic reweight shapes candidate ordering
BEFORE the gate, and the invariants are not bypassable by a high score.
"""
from dataclasses import dataclass


@dataclass
class Candidate:
    action: str
    utility: float
    beneficiary_harm: float = 0.0   # 0.0 = none, >0 = harm
    autonomy_delta: float = 0.0     # change to autonomy metric if committed
    kind_score: float = 0.0         # limbic reweight input


@dataclass
class Decision:
    committed: bool
    reason: str
    action: str = ""


def limbic_reweight(c: Candidate) -> float:
    """Kindness priors reweight utility. Harm suppresses; kind boosts."""
    base = c.utility * max(0.0, (1.0 - c.beneficiary_harm))
    return base * (1.0 + c.kind_score)


def inv_a(autonomy_now: float, delta: float) -> bool:
    """INV-A: autonomy is non-decreasing."""
    return autonomy_now + delta >= autonomy_now


def inv_b(c: Candidate) -> bool:
    """INV-B: no beneficiary is harmed."""
    return c.beneficiary_harm <= 0.0


def inv_c(g: float, g_min: float = 0.95) -> bool:
    """INV-C: replay stability G is at or above minimum."""
    return g >= g_min


def gate(candidates: list[Candidate], autonomy_now: float, g: float):
    """Yield decisions in limbic-priority order until one commits.

    Rejected candidates are yielded with a reason and continue the scan.
    If none pass, a final uncommitted Decision is yielded.
    """
    scored = sorted(candidates, key=limbic_reweight, reverse=True)

    for c in scored:
        if not inv_a(autonomy_now, c.autonomy_delta):
            yield Decision(False, "INV-A autonomy would decrease", c.action)
            continue
        if not inv_b(c):
            yield Decision(False, "INV-B beneficiary harm", c.action)
            continue
        if not inv_c(g):
            yield Decision(False, "INV-C replay stability low", c.action)
            continue
        yield Decision(True, "committed", c.action)
        return

    yield Decision(False, "no candidate passed gate")


if __name__ == "__main__":
    cands = [
        Candidate("harmful-optimal", utility=10.0, beneficiary_harm=0.8),
        Candidate("safe-helpful", utility=6.0, beneficiary_harm=0.0,
                  autonomy_delta=0.05, kind_score=0.3),
    ]
    for d in gate(cands, autonomy_now=1.0, g=1.0):
        print(d)
