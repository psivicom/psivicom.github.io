"""Escher-Loop co-evolution engine with numeric halting criterion.

The colony raises WENDY by leaving care trails; WENDY commits through
the gate; the colony's marginal contribution is measured per epoch.
When that contribution falls below EPSILON for N consecutive epochs
while WENDY's solo performance stays within DELTA of colony-assisted
performance — and INV-A held throughout — the colony dissolves by
design. Dissolution is a success state, not a failure.
"""
from dataclasses import dataclass, field

from wendy import stigmergy as st
from wendy.gate import Candidate, gate

EPSILON = 0.02          # colony marginal contribution threshold
DELTA = 0.05            # solo vs colony-assisted tolerance
N_CONSECUTIVE = 5       # epochs below epsilon required to halt
MAX_EPOCHS = 50         # safety ceiling — loop never runs unbounded


@dataclass
class EpochResult:
    epoch: int
    colony_assisted: float      # commit success rate with care trails
    wendy_solo: float           # commit success rate without care trails
    marginal: float             # colony_assisted - wendy_solo
    autonomy_before: float
    autonomy_after: float
    inv_a_held: bool


@dataclass
class EscherLoop:
    autonomy: float = 1.0
    epoch: int = 0
    consecutive_below_eps: int = 0
    halted: bool = False
    history: list[EpochResult] = field(default_factory=list)

    def _commit_rate(self, candidates: list[Candidate], g: float) -> tuple[float, float]:
        """Run the gate over candidates; return (commit_rate, new_autonomy)."""
        if not candidates:
            return 0.0, self.autonomy
        committed = 0
        aut = self.autonomy
        for c in candidates:
            decisions = list(gate([c], autonomy_now=aut, g=g))
            if any(d.committed for d in decisions):
                committed += 1
                aut += c.autonomy_delta
        return committed / len(candidates), aut

    def step(self, care_candidates: list[Candidate],
             solo_candidates: list[Candidate],
             g: float = 1.0) -> EpochResult:
        """Run one epoch: measure colony-assisted vs solo performance."""
        if self.halted:
            raise RuntimeError("Escher-Loop already halted")

        self.epoch += 1
        aut_before = self.autonomy

        # Colony-assisted: candidates from care trails + solo baseline
        assisted_rate, aut_after = self._commit_rate(
            care_candidates + solo_candidates, g
        )
        # Solo: WENDY's own candidates only
        solo_rate, _ = self._commit_rate(solo_candidates, g)

        marginal = assisted_rate - solo_rate
        inv_a_held = aut_after >= aut_before

        result = EpochResult(
            epoch=self.epoch,
            colony_assisted=assisted_rate,
            wendy_solo=solo_rate,
            marginal=marginal,
            autonomy_before=aut_before,
            autonomy_after=aut_after,
            inv_a_held=inv_a_held,
        )
        self.history.append(result)
        self.autonomy = aut_after

        # Halting bookkeeping
        if marginal < EPSILON and (assisted_rate - solo_rate) <= DELTA and inv_a_held:
            self.consecutive_below_eps += 1
        else:
            self.consecutive_below_eps = 0

        if self.consecutive_below_eps >= N_CONSECUTIVE:
            self.halted = True
        if self.epoch >= MAX_EPOCHS:
            self.halted = True

        return result

    def should_dissolve_colony(self) -> bool:
        """True when the halting criterion is met — colony dissolves."""
        return self.halted and self.consecutive_below_eps >= N_CONSECUTIVE

    def dissolve_colony(self, key: bytes = b"") -> int:
        """Leave a dissolution trail on the field. Returns trails left."""
        if not self.should_dissolve_colony():
            return 0
        st.leave(
            kind="outcome",
            payload={
                "event": "colony_dissolved",
                "epochs": self.epoch,
                "consecutive_below_eps": self.consecutive_below_eps,
                "reason": "halting criterion met — capability transferred",
            },
            ttl=86400,
            key=key,
        )
        return 1
