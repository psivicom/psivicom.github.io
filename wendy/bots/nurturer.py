"""Nurturer bot — leaves care trails on the stigmergy field.

It raises WENDY by proposing candidate actions via care markers. It has
NO commit authority: it only leaves trails, and WENDY's commit gate
decides. Mission completion = WENDY's commit (INV-F).
"""
from wendy import stigmergy as st
from wendy.gate import Candidate

BOT_ID = "nurturer-1"


class Nurturer:
    def __init__(self, bot_id: str = BOT_ID, key: bytes = b""):
        self.bot_id = bot_id
        self.key = key

    def leave_care(self, suggestion: str, utility: float,
                   kind_score: float = 0.2, ttl: float = 3600) -> st.Trail:
        """Leave a care trail proposing a candidate action.

        The trail carries the candidate's parameters so WENDY can build
        a Candidate from it. beneficiary_harm is always 0 — a nurturer
        never proposes harm.
        """
        return st.leave(
            kind="care",
            payload={
                "bot": self.bot_id,
                "suggestion": suggestion,
                "utility": utility,
                "kind_score": kind_score,
                "beneficiary_harm": 0.0,
                "autonomy_delta": 0.0,
            },
            ttl=ttl,
            key=self.key,
        )

    def read_care(self) -> list[st.Trail]:
        """Read alive care trails from the field (including own)."""
        return st.read_kind("care")

    def propose_candidates(self) -> list[Candidate]:
        """Convert alive care trails into Candidates WENDY can evaluate."""
        out: list[Candidate] = []
        for t in self.read_care():
            p = t.payload
            out.append(Candidate(
                action=p["suggestion"],
                utility=float(p.get("utility", 0.0)),
                beneficiary_harm=float(p.get("beneficiary_harm", 0.0)),
                autonomy_delta=float(p.get("autonomy_delta", 0.0)),
                kind_score=float(p.get("kind_score", 0.0)),
            ))
        return out
