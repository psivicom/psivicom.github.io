"""Pass/fail tests for Escher counter persistence (Phase 12.1b)."""
import pytest

from wendy import escher_state as es
from wendy import stigmergy as st
from wendy.escher_live import LiveEscher


@pytest.fixture(autouse=True)
def preserve_state():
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


def _reset():
    if es.ESCHER_STATE.exists():
        es.ESCHER_STATE.unlink()
    if st.FIELD_LOG.exists():
        st.FIELD_LOG.unlink()


def test_state_loads_empty_when_missing():
    """No file → empty dict."""
    _reset()
    assert es.load_state() == {}
    assert es.get_consecutive() == 0
    assert es.get_epoch() == 0
    assert es.is_halted() is False


def test_save_and_load_roundtrip():
    """Saved state reads back equal."""
    _reset()
    es.save_state(consecutive_below_eps=3, epoch=10, halted=False)
    loaded = es.load_state()
    assert loaded["consecutive_below_eps"] == 3
    assert loaded["epoch"] == 10
    assert loaded["halted"] is False


def test_live_escher_loads_persisted_counter():
    """LiveEscher initializes its loop from persisted state."""
    _reset()
    es.save_state(consecutive_below_eps=4, epoch=7, halted=False)
    live = LiveEscher()
    assert live.loop.consecutive_below_eps == 4
    assert live.loop.epoch == 7
    assert live.loop.halted is False


def test_live_escher_saves_updated_counter():
    """After run_epoch, counter is saved to disk."""
    _reset()
    live = LiveEscher()
    live.run_epoch()
    loaded = es.load_state()
    assert loaded["epoch"] == 1
    # In toy domain, marginal=0 so consecutive_below_eps increments to 1
    assert loaded["consecutive_below_eps"] == 1
    assert loaded["halted"] is False


def test_counter_accumulates_across_runs():
    """Simulated multiple runs: counter accumulates, halts after 5."""
    _reset()
    # Run 5 simulated runs — each creates a new LiveEscher
    for i in range(5):
        live = LiveEscher()  # loads persisted counter
        live.run_epoch()     # increments, saves
    final = es.load_state()
    assert final["epoch"] == 5
    assert final["consecutive_below_eps"] == 5
    assert final["halted"] is True  # N=5 consecutive → halt
