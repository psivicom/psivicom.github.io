"""Pass/fail tests for the live Escher integration in brain.py (Phase 10)."""
from wendy import stigmergy as st
from wendy.escher_live import LiveEscher


def _reset_field():
    if st.FIELD_LOG.exists():
        st.FIELD_LOG.unlink()


def test_live_escher_runs_one_epoch():
    """One call to run_epoch produces an epoch with the expected fields."""
    _reset_field()
    live = LiveEscher()
    epoch = live.run_epoch()
    assert epoch["epoch"] == 1
    assert "colony_assisted" in epoch
    assert "wendy_solo" in epoch
    assert "marginal" in epoch
    assert "halted" in epoch


def test_live_escher_halts_after_n_epochs():
    """The loop halts after N_CONSECUTIVE epochs of no marginal contribution."""
    _reset_field()
    live = LiveEscher()
    history = live.run_until_halt(max_epochs=10)
    assert live.loop.halted is True
    assert live.loop.should_dissolve_colony() is True
    assert len(history) >= 1


def test_live_escher_field_compacts_between_epochs():
    """Field does not grow unbounded across epochs."""
    _reset_field()
    live = LiveEscher()
    for _ in range(3):
        live.run_epoch()
    lines = st.FIELD_LOG.read_text().splitlines() if st.FIELD_LOG.exists() else []
    # Each epoch leaves a care trail (alive ttl 3600) — after compact,
    # the field has the alive trails. Expect <= ~10 lines after 3 epochs.
    assert len(lines) <= 10


def test_live_escher_dissolution_leaves_trail():
    """Dissolution writes colony_dissolved to the field."""
    _reset_field()
    live = LiveEscher()
    live.run_until_halt(max_epochs=10)
    n = live.dissolve_colony()
    assert n == 1
    outcomes = st.read_kind("outcome")
    assert any(o.payload.get("event") == "colony_dissolved" for o in outcomes)


def test_brain_runs_escher_epoch_without_error():
    """The brain main() should not crash on the Escher epoch."""
    # This test doesn't run the full brain — that requires the manifest
    # and the secret. Instead it confirms LiveEscher importable and
    # run_epoch works with a clean field.
    _reset_field()
    live = LiveEscher()
    epoch = live.run_epoch()
    assert epoch["epoch"] == 1
    # No commit failure should occur in the toy domain
    assert epoch["colony_assisted"] >= 0
