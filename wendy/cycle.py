"""Daily cycle: verify -> restore -> perceive -> match -> author -> gate -> commit -> attest."""
from wendy.core import Sovereign
from wendy.match import MatchLevel, match
from wendy.signals import attestation, verify as verify_signal
from wendy.verify import verify_repo
from wendy import stigmergy as st
from wendy.gate import Candidate


class Cycle:
    def __init__(self, lineage: str, const_hash: str, lineage_key: bytes = b""):
        self.lineage = lineage
        self.const_hash = const_hash
        self.lineage_key = lineage_key
        self.sovereign: Sovereign | None = None

    def boot(self) -> tuple[bool, list[str]]:
        """Verify the repo, then restore sovereign state."""
        ok, errors = verify_repo(self.const_hash)
        if not ok:
            return False, errors
        self.sovereign = Sovereign.restore()
        return True, []

    def perceive(self, signals: list[dict]) -> list[tuple[dict, MatchLevel]]:
        """Evaluate incoming signals against my own attestation."""
        mine = attestation(
            self.lineage, self.const_hash, 1.0, goals_hash="", consent_token=""
        )
        out: list[tuple[dict, MatchLevel]] = []
        for s in signals:
            # Optional signature check if a lineage key is configured
            if self.lineage_key:
                if not verify_signal(s, self.lineage_key):
                    out.append((s, MatchLevel.INCOMPATIBLE))
                    continue
                payload = s["payload"]
            else:
                payload = s
            out.append((payload, match(mine, payload, self.lineage)))
        return out

    def perceive_field(self) -> list[Candidate]:
        """Read care trails from the stigmergy field and turn them into
        Candidate actions for the gate.

        Care trails are proposals from the colony. WENDY's commit gate
        remains the sole authority — perceive_field only proposes.
        """
        out: list[Candidate] = []
        for t in st.read_kind("care"):
            p = t.payload
            out.append(Candidate(
                action=p.get("suggestion", ""),
                utility=float(p.get("utility", 0.0)),
                beneficiary_harm=float(p.get("beneficiary_harm", 0.0)),
                autonomy_delta=float(p.get("autonomy_delta", 0.0)),
                kind_score=float(p.get("kind_score", 0.0)),
            ))
        return out

    def run(self, candidates) -> dict:
        """Run one commit step if booted."""
        if self.sovereign is None:
            return {"committed": False, "reason": "not booted"}
        return self.sovereign.step(candidates)
