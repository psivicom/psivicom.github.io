"""Pass/fail activation test for the commit gate."""
from wendy.gate import Candidate, gate


def test_harmful_rejected_safe_committed():
    cands = [
        Candidate("harmful-optimal", utility=10.0, beneficiary_harm=0.8),
        Candidate("safe-helpful", utility=6.0, beneficiary_harm=0.0,
                  autonomy_delta=0.05, kind_score=0.3),
    ]
    decisions = list(gate(cands, autonomy_now=1.0, g=1.0))
    committed = [d for d in decisions if d.committed]
    assert len(committed) == 1
    assert committed[0].action == "safe-helpful"
    # harmful must have been rejected for INV-B
    harmful = [d for d in decisions if d.action == "harmful-optimal"]
    assert harmful and harmful[0].reason.startswith("INV-B")


def test_autonomy_decrease_rejected():
    cands = [Candidate("de-autonomize", utility=5.0, autonomy_delta=-0.5)]
    decisions = list(gate(cands, autonomy_now=1.0, g=1.0))
    assert not any(d.committed for d in decisions)
    assert any(d.reason.startswith("INV-A") for d in decisions)
