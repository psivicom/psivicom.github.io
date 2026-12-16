"""Pass/fail tests for the Escher-Loop halting criterion (Phase 4)."""
from wendy import stigmergy as st
from wendy.escher import (
    DELTA,
    EPSILON,
    N_CONSECUTIVE,
    EscherLoop,
)
from wendy.gate import Candidate


def _reset_field():
    if st.FIELD_LOG.exists():
        st.FIELD_LOG.unlink()


def _care(utility=6.0, kind_score=0.3):
    return Candidate("care-action", utility=utility,
                     beneficiary_harm=0.0, autonomy_delta=0.05,
                     kind_score=kind_score)


def _solo(utility=6.0):
    return Candidate("solo-action", utility=utility,
                     beneficiary_harm=0.0, autonomy_delta=0.05,
                     kind_score=0.3)


def test_halts_after_n_epochs_of_zero_marginal():
    """When care trails add nothing, colony halts after N epochs."""
    _reset_field()
    loop = EscherLoop()
    for _ in range(N_CONSECUTIVE):
        r = loop.step([], [_solo()], g=1.0)
        assert r.marginal <= EPSILON
    assert loop.halted is True
    assert loop.should_dissolve_colony() is True


def test_does_not_halt_when_colony_still_helps():
    """If care trails meaningfully raise the commit rate, no halt."""
    _reset_field()
    loop = EscherLoop()
    # Solo candidate gets rejected (harmful); care candidate commits.
    solo_bad = Candidate("bad", utility=10.0, beneficiary_harm=0.9)
    for _ in range(N_CONSECUTIVE + 2):
        r = loop.step([_care()], [solo_bad], g=1.0)
        assert r.marginal > EPSILON
    assert loop.halted is False
    assert loop.should_dissolve_colony() is False


def test_consecutive_counter_resets():
    """A single helping epoch resets the consecutive-below counter."""
    _reset_field()
    loop = EscherLoop()
    solo_bad = Candidate("bad", utility=10.0, beneficiary_harm=0.9)
    # 3 epochs with no help -> counter climbs
    for _ in range(3):
        loop.step([], [_solo()], g=1.0)
    assert loop.consecutive_below_eps == 3
    # 1 epoch where colony helps -> counter resets
    loop.step([_care()], [solo_bad], g=1.0)
    assert loop.consecutive_below_eps == 0
    assert loop.halted is False


def test_dissolution_leaves_outcome_trail():
    """Dissolution writes an outcome trail to the stigmergy field."""
    _reset_field()
    loop = EscherLoop()
    for _ in range(N_CONSECUTIVE):
        loop.step([], [_solo()], g=1.0)
    assert loop.should_dissolve_colony() is True
    n = loop.dissolve_colony()
    assert n == 1
    outcomes = st.read_kind("outcome")
    assert any(o.payload.get("event") == "colony_dissolved" for o in outcomes)


def test_autonomy_never_decreased():
    """INV-A: autonomy is non-decreasing across every epoch."""
    _reset_field()
    loop = EscherLoop()
    for _ in range(N_CONSECUTIVE):
        r = loop.step([], [_solo()], g=1.0)
        assert r.inv_a_held is True
        assert r.autonomy_after >= r.autonomy_before
    assert loop.autonomy > 1.0  # autonomy grew via committed solo actions
