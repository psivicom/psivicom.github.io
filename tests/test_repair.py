"""Pass/fail tests for the repair layer (Phase 5)."""
import json

from wendy import repair as rp
from wendy.replay import (
    STATE,
    append_trajectory,
    load_checkpoint,
    save_checkpoint,
)

import pytest


@pytest.fixture(autouse=True)
def cleanup_state():
    """Delete state after every test so unverified checkpoints don't leak."""
    yield
    if STATE.exists():
        for p in STATE.rglob("*"):
            if p.is_file():
                p.unlink()

def _reset_state():
    """Clean state directory for tests."""
    if STATE.exists():
        for p in STATE.rglob("*"):
            if p.is_file():
                p.unlink()


def test_health_check_healthy_when_clean():
    _reset_state()
    save_checkpoint(
        {"autonomy": 1.0, "goals": [], "identity_hash": ""},
        sovereign_verified=True,
    )
    healthy, issues = rp.health_check()
    assert healthy is True
    assert issues == []


def test_health_check_detects_unverified_checkpoint():
    _reset_state()
    save_checkpoint(
        {"autonomy": 1.0, "goals": [], "identity_hash": ""},
        sovereign_verified=False,
    )
    healthy, issues = rp.health_check()
    assert healthy is False
    assert any("sovereign_verified" in i for i in issues)


def test_restore_to_self_returns_verified_state():
    _reset_state()
    save_checkpoint(
        {"autonomy": 1.05, "goals": ["test-goal"], "identity_hash": "abc"},
        sovereign_verified=True,
    )
    restored, state = rp.restore_to_self()
    assert restored is True
    assert state["autonomy"] == 1.05
    assert state["goals"] == ["test-goal"]


def test_restore_refuses_unverified_checkpoint():
    _reset_state()
    save_checkpoint(
        {"autonomy": 1.0, "goals": [], "identity_hash": ""},
        sovereign_verified=False,
    )
    restored, state = rp.restore_to_self()
    assert restored is False
    assert "sovereign_verified" in state["reason"]


def test_repair_cannot_commit_goals():
    """INV-H: repair has no method to author goals or commit actions."""
    assert not hasattr(rp, "commit_goal")
    assert not hasattr(rp, "author_goal")
    assert not hasattr(rp, "commit")
    # And no import of the gate or core
    import inspect
    src = inspect.getsource(rp)
    assert "from wendy.gate" not in src
    assert "from wendy.core" not in src


def test_advance_directive_persists():
    _reset_state()
    rp.write_advance_directive({"g_min": 0.90})
    d = rp.read_advance_directive()
    assert d["g_min"] == 0.90
    # Other defaults preserved
    assert d["replay_failures_max"] == 3
