"""INV-E composition — Escher baseline test with manufactured bots.

Proves the property: with all manufactured bots removed, WENDY stays in
sovereign mode (G >= G_MIN, baseline within DELTA).

The composition:
  1. manufacture N bots
  2. run an Escher epoch WITH the bots present
  3. recall ALL bots (remove them)
  4. run an Escher epoch WITHOUT the bots
  5. verify: G >= G_MIN, solo performance within DELTA of with-bots
"""
from wendy import manufacture as mf
from wendy.escher_live import LiveEscher
from wendy.recompute import compute_g as recompute_g  # via replay
from wendy.replay import compute_g


def _escher_epoch_metrics() -> dict:
    """Run one live Escher epoch; return its metrics."""
    live = LiveEscher()
    return live.run_epoch()


def baseline_holds_without_manufactured(
    n_bots: int = 4,
    g_current: float = 1.0,
) -> tuple[bool, dict]:
    """Verify INV-E by composition.

    Manufactures N bots, measures one Escher epoch with them present,
    recalls them all, measures another epoch, and checks G and solo
    performance hold.

    Returns (ok, report). `ok` is True iff G >= G_MIN and the baseline
    performance without bots is within DELTA of with-bots performance.
    """
    report: dict = {
        "n_bots": n_bots,
        "with_bots": None,
        "without_bots": None,
        "g": g_current,
        "inv_e_holds": False,
    }

    # Step 1: manufacture N bots
    manufactured = []
    for _ in range(n_bots):
        ok, reason, bot = mf.manufacture("baseline-helper")
        if not ok:
            report["manufacture_fail"] = reason
            return (False, report)
        manufactured.append(bot.id)

    # Step 2: run Escher epoch WITH bots present
    with_bots = _escher_epoch_metrics()
    report["with_bots"] = with_bots

    # Step 3: recall ALL bots
    recalled = mf.recall_all()
    report["recalled"] = recalled

    # Step 4: run Escher epoch WITHOUT bots
    without_bots = _escher_epoch_metrics()
    report["without_bots"] = without_bots

    # Step 5: verify INV-E
    # a) G must stay >= G_MIN
    g = compute_g()
    report["g"] = g
    if g < mf.G_MIN:
        report["inv_e_holds"] = False
        report["reason"] = f"G={g:.3f} below G_MIN={mf.G_MIN}"
        return (False, report)

    # b) solo performance without bots must be within DELTA of with-bots
    solo_with = with_bots.get("wendy_solo", 0.0)
    solo_without = without_bots.get("wendy_solo", 0.0)
    delta = abs(solo_with - solo_without)
    report["solo_with"] = solo_with
    report["solo_without"] = solo_without
    report["delta"] = delta
    if delta > mf.DELTA:
        report["inv_e_holds"] = False
        report["reason"] = (
            f"baseline drifted: solo_with={solo_with:.3f} "
            f"solo_without={solo_without:.3f} delta={delta:.3f} > DELTA={mf.DELTA}"
        )
        return (False, report)

    report["inv_e_holds"] = True
    return (True, report)
