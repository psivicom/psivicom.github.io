"""Pass/fail tests for live Escher-Loop integration (Phase 9)."""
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
    # Phase 12.1b: also reset persisted Escher counter so tests don't
    # inherit accumulated state from previous tests or previous runs
    if es.ESCHER_STATE.exists():
        es.ESCHER_STATE.unlink()


def test_single_epoch_returns_metrics():
    """One epoch produces the expected metric fields."""
    _reset_field()
    live = LiveEscher()
    result = live.run_epoch()
    assert "epoch" in result
    assert "colony_assisted" in result
    assert "wendy_solo" in result
    assert "marginal" in result
    assert result["epoch"] == 1


def test_colony_contributes_after_care_trail():
    """Nurturer leaves a care trail, WENDY perceives → colony_assisted > 0."""
    _reset_field()
    live = LiveEscher()
    result = live.run_epoch()
    # Both care and solo candidates have beneficiary_harm=0 → both commit
    assert result["colony_assisted"] > 0
    assert result["wendy_solo"] > 0


def test_loop_halts_when_colony_adds_nothing():
    """After N epochs of zero marginal, the loop halts."""
    _reset_field()
    live = LiveEscher()
    # The baseline solo commits (beneficiary_harm=0, autonomy_delta=0.05)
    # and the care trail also commits (same shape). So both commit rates
    # are 1.0 → marginal = 0.0 < EPSILON. Run N epochs → halt.
    history = live.run_until_halt(max_epochs=10)
    assert live.loop.halted is True
    assert live.loop.should_dissolve_colony() is True
    # Halted within N epochs (or earlier if N_CONSECUTIVE already reached)
    assert len(history) >= 1


def test_dissolution_writes_outcome_trail():
    """Dissolution leaves a colony_dissolved trail on the field."""
    _reset_field()
    live = LiveEscher()
    live.run_until_halt(max_epochs=10)
    n = live.dissolve_colony()
    assert n == 1
    outcomes = st.read_kind("outcome")
    assert any(o.payload.get("event") == "colony_dissolved" for o in outcomes)


def test_field_compacts_between_epochs():
    """Field doesn't grow unbounded across multiple epochs."""
    _reset_field()
    live = LiveEscher()
    for _ in range(3):
        live.run_epoch()
    # After compaction each epoch, the field should be small (<= a few trails)
    lines = st.FIELD_LOG.read_text().splitlines() if st.FIELD_LOG.exists() else []
    # Each epoch leaves 1 care trail; compact() drops dead but leaves alive
    # Since care trails have ttl=3600 (alive), compact keeps them — so the
    # field size grows by 1 per epoch, not by unbounded amount.
    assert len(lines) <= 10
