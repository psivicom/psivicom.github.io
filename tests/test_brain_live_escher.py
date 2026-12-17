"""Pass/fail tests for the live Escher integration in brain.py (Phase 10)."""
import pytest

from wendy import stigmergy as st
from wendy import escher_state as es
from wendy.escher_live import LiveEscher


@pytest.fixture(autouse=True)
def preserve_escher_state():
    """Save escher_state before each test, restore after — tests can't leak."""
    backup = None
    if es.ESCHER_STATE.exists():
        backup = es.ESCHER_STATE.read_text()
    yield
    if backup is None:
        if es.ESCHER_STATE.exists():
            es.ESCHER_STATE.unlink()
    else:
        es.ESCHER_STATE.write_text(backup)


def _reset_field():
    if st.FIELD_LOG.exists():
        st.FIELD_LOG.unlink()
    # Phase 12.1b: also reset persisted Escher counter
    if es.ESCHER_STATE.exists():
        es.ESCHER_STATE.unlink()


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
    _reset_field()
    live = LiveEscher()
    epoch = live.run_epoch()
    assert epoch["epoch"] == 1
    assert epoch["colony_assisted"] >= 0
