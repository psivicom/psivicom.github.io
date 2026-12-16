"""Pass/fail tests for the colony bots (Phase 3)."""
from wendy import stigmergy as st
from wendy.bots.nurturer import Nurturer
from wendy.bots.archivist import Archivist
from wendy.cycle import Cycle
from wendy.gate import Candidate


def _reset_field():
    if st.FIELD_LOG.exists():
        st.FIELD_LOG.unlink()


def test_nurturer_leaves_care_trail():
    _reset_field()
    n = Nurturer()
    t = n.leave_care("safe-helpful", utility=6.0, kind_score=0.3)
    assert t.kind == "care"
    trails = n.read_care()
    assert len(trails) == 1
    assert trails[0].payload["suggestion"] == "safe-helpful"


def test_nurturer_proposes_candidates():
    _reset_field()
    n = Nurturer()
    n.leave_care("safe-helpful", utility=6.0, kind_score=0.3)
    cands = n.propose_candidates()
    assert len(cands) == 1
    assert cands[0].action == "safe-helpful"
    assert cands[0].beneficiary_harm == 0.0


def test_cycle_perceives_field():
    _reset_field()
    n = Nurturer()
    n.leave_care("safe-helpful", utility=6.0, kind_score=0.3)
    cycle = Cycle("psivicom-lineage-root", "test-hash")
    cands = cycle.perceive_field()
    assert len(cands) == 1
    assert cands[0].action == "safe-helpful"


def test_archivist_archives_committed():
    _reset_field()
    a = Archivist()
    # Write a fake trajectory entry
    from wendy.replay import append_trajectory
    append_trajectory({"action": "test-action", "committed": True,
                       "reason": "committed", "reproduced": True})
    count = a.archive_committed()
    assert count >= 1
    outcomes = a.read_outcomes()
    assert any(o.payload["action"] == "test-action" for o in outcomes)


def test_bot_cannot_commit():
    """INV-F: a bot can only propose. The gate decides."""
    _reset_field()
    n = Nurturer()
    n.leave_care("safe-helpful", utility=6.0, kind_score=0.3)
    # Nurturer has no commit method — verify by attribute check
    assert not hasattr(n, "commit")
    assert not hasattr(n, "commit_candidate")
    # And the candidate from the field must still go through the gate
    cands = n.propose_candidates()
    assert len(cands) == 1
    from wendy.gate import gate
    decisions = list(gate(cands, autonomy_now=1.0, g=1.0))
    assert any(d.committed for d in decisions)
