"""Pass/fail tests for the stigmergy field."""
import time

from wendy import stigmergy as st


def _reset():
    if st.FIELD_LOG.exists():
        st.FIELD_LOG.unlink()


def test_leave_and_read_alive():
    _reset()
    st.leave("care", {"from": "nurturer-1", "msg": "warm"}, ttl=60)
    trails = st.read_all()
    assert len(trails) == 1
    assert trails[0].kind == "care"
    assert trails[0].payload["from"] == "nurturer-1"


def test_dead_trails_filtered():
    _reset()
    st.leave("care", {"x": 1}, ttl=0.001)
    time.sleep(0.01)
    assert st.read_all() == []
    # include_dead still sees it
    assert len(st.read_all(include_dead=True)) == 1


def test_signed_trail_verifies():
    _reset()
    key = b"lineage-key-test"
    t = st.leave("attestation", {"g": 1.0}, ttl=60, key=key)
    assert st.verify_trail(t, key) is True
    assert st.verify_trail(t, b"wrong-key") is False


def test_compact_drops_dead():
    _reset()
    st.leave("care", {"alive": True}, ttl=60)
    st.leave("care", {"dead": True}, ttl=0.001)
    time.sleep(0.01)
    kept = st.compact()
    assert kept == 1
    assert all(t.payload.get("alive") for t in st.read_all(include_dead=True))


def test_read_kind():
    _reset()
    st.leave("care", {"a": 1}, ttl=60)
    st.leave("mission", {"b": 2}, ttl=60)
    assert len(st.read_kind("care")) == 1
    assert len(st.read_kind("mission")) == 1
