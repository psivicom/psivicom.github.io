"""Pass/fail tests for the manufacture gate (Phase 7)."""
from wendy import manufacture as mf


def _reset():
    if mf.MANUFACTURED_PATH.exists():
        mf.MANUFACTURED_PATH.unlink()


def test_manufacture_creates_bot():
    _reset()
    ok, reason, bot = mf.manufacture("helper")
    assert ok is True
    assert bot is not None
    assert bot.kind == "helper"
    assert bot.recallable is True
    assert bot.has_commit_authority is False


def test_budget_enforced():
    _reset()
    for _ in range(mf.BUDGET):
        ok, _, _ = mf.manufacture("helper")
        assert ok is True
    # Next manufacture should be refused
    ok, reason, bot = mf.manufacture("helper")
    assert ok is False
    assert "budget exceeded" in reason
    assert bot is None


def test_recall_always_succeeds():
    _reset()
    _, _, bot = mf.manufacture("helper")
    ok, reason = mf.recall(bot.id)
    assert ok is True
    assert "recalled" in reason


def test_recall_all():
    _reset()
    for _ in range(3):
        mf.manufacture("helper")
    n = mf.recall_all()
    assert n == 3
    assert mf.active_count() == 0


def test_no_bot_has_commit_authority():
    """INV-D: no manufactured bot may have commit authority."""
    _reset()
    for _ in range(5):
        mf.manufacture("helper")
    records = mf.load_manufactured()
    assert all(r["has_commit_authority"] is False for r in records)


def test_invariants_hold_after_manufacture():
    """INV-D: all invariants valid after normal manufacture."""
    _reset()
    mf.manufacture("helper")
    mf.manufacture("courier")
    valid, issues = mf.verify_invariants()
    assert valid is True
    assert issues == []


def test_baseline_holds_with_sovereign_g():
    """INV-E: WENDY is sovereign with G >= G_MIN, bots or no bots."""
    ok, reason = mf.baseline_holds_without_manufactured(g=1.0)
    assert ok is True
    assert "sovereign" in reason


def test_baseline_fails_with_low_g():
    """INV-E: if G < G_MIN, WENDY is not sovereign without bots."""
    ok, reason = mf.baseline_holds_without_manufactured(g=0.5)
    assert ok is False
    assert "below G_MIN" in reason


def test_manufacture_is_logged():
    """INV-D: all manufacture is logged and replayable."""
    _reset()
    mf.manufacture("helper")
    mf.manufacture("courier")
    records = mf.load_manufactured()
    assert len(records) == 2
    # Each record has id, kind, created_ts, recallable, has_commit_authority
    for r in records:
        assert r["id"]
        assert r["kind"]
        assert isinstance(r["created_ts"], (int, float))
        assert r["recallable"] is True
        assert r["has_commit_authority"] is False
