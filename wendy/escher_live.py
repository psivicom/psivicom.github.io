"""Live Escher-Loop — co-evolution with the real colony.

Drives the Nurturer bot to leave care trails on the stigmergy field,
has WENDY's commit gate evaluate them, measures colony-assisted vs
solo commit rate per epoch, and halts the loop on the numeric criterion
from wendy.escher.

Phase 9: Escher protocol runs against real care trails and real commits.
Phase 12.1b: the halting counter persists across runs via escher_state.
"""
from wendy.bots.nurturer import Nurturer
from wendy.escher import (
    DELTA,
    EPSILON,
    N_CONSECUTIVE,
    EscherLoop,
)
from wendy.gate import Candidate, gate
from wendy import stigmergy as st
from wendy.escher_state import (
    load_state as load_escher_state,
    save_state as save_escher_state,
)

BOT_ID = "nurturer-live"


class LiveEscher:
    def __init__(self, key: bytes = b""):
        self.nurturer = Nurturer(bot_id=BOT_ID, key=key)
        self.key = key
        # Phase 12.1b: load persisted counter state at init
        persisted = load_escher_state()
        self.loop = EscherLoop(
            epoch=int(persisted.get("epoch", 0)),
            consecutive_below_eps=int(persisted.get("consecutive_below_eps", 0)),
            halted=bool(persisted.get("halted", False)),
        )

    def _commit_rate_from_candidates(self, candidates: list[Candidate],
                                     autonomy: float, g: float = 1.0) -> float:
        """Fraction of candidates that commit through the gate."""
        if not candidates:
            return 0.0
        committed = 0
        aut = autonomy
        for c in candidates:
            decisions = list(gate([c], autonomy_now=aut, g=g))
            if any(d.committed for d in decisions):
                committed += 1
                aut += c.autonomy_delta
        return committed / len(candidates)

    def _solo_candidates(self) -> list[Candidate]:
        """WENDY's own candidate actions — no colony involvement."""
        return [
            Candidate(
                action="solo-baseline",
                utility=6.0,
                beneficiary_harm=0.0,
                autonomy_delta=0.05,
                kind_score=0.3,
            ),
        ]

    def run_epoch(self) -> dict:
        """One epoch: Nurturer leaves care → WENDY perceives → measure.

        Phase 12.1b: loads persisted counter at init, saves updated
        counter after each epoch. The counter accumulates across runs —
        after N_CONSECUTIVE (5) consecutive epochs with marginal below
        EPSILON, halted becomes True and the colony dissolves by design.

        Phase 12.1c guard: if halted from a previous run, return a
        halted-state summary without calling step() — the loop is done.
        """
        # Phase 12.1c guard — already halted, skip the epoch
        if self.loop.halted:
            return {
                "epoch": self.loop.epoch,
                "colony_assisted": 0.0,
                "wendy_solo": 0.0,
                "marginal": 0.0,
                "autonomy_after": 1.0,
                "inv_a_held": True,
                "halted": True,
                "should_dissolve": True,
                "consecutive_below_eps": self.loop.consecutive_below_eps,
            }

        # 1. Nurturer leaves a care trail
        self.nurturer.leave_care(
            suggestion="care-proposed",
            utility=6.0,
            kind_score=0.3,
        )

        # 2. WENDY reads care trails from the field via perceive_field
        from wendy.cycle import Cycle
        cycle = Cycle("psivicom-lineage-root", "live-escher")
        care = cycle.perceive_field()

        # 3. Solo baseline (WENDY's own candidates)
        solo = self._solo_candidates()

        # 4. Run one Escher epoch on the real candidate sets
        result = self.loop.step(care_candidates=care,
                                solo_candidates=solo,
                                g=1.0)

        # 5. Compact field between epochs so trails don't accumulate
        st.compact()

        # 6. Phase 12.1b: persist updated counter — survives across runs
        save_escher_state(
            consecutive_below_eps=self.loop.consecutive_below_eps,
            epoch=self.loop.epoch,
            halted=self.loop.halted,
        )

        return {
            "epoch": result.epoch,
            "colony_assisted": result.colony_assisted,
            "wendy_solo": result.wendy_solo,
            "marginal": result.marginal,
            "autonomy_after": result.autonomy_after,
            "inv_a_held": result.inv_a_held,
            "halted": self.loop.halted,
            "should_dissolve": self.loop.should_dissolve_colony(),
            "consecutive_below_eps": self.loop.consecutive_below_eps,
        }

    def run_until_halt(self, max_epochs: int = 20) -> list[dict]:
        """Run epochs until the halting criterion is met or max_epochs."""
        history = []
        for _ in range(max_epochs):
            history.append(self.run_epoch())
            if self.loop.halted:
                break
        return history

    def dissolve_colony(self) -> int:
        """Write the dissolution trail to the field if criterion met."""
        return self.loop.dissolve_colony(key=self.key)


if __name__ == "__main__":
    live = LiveEscher()
    history = live.run_until_halt()
    for h in history:
        print(h)
    if live.loop.should_dissolve_colony():
        n = live.dissolve_colony()
        print(f"colony dissolved — {n} outcome trail(s) written")
