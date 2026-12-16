"""Sovereign core: self-authored goals, identity, commit loop."""
from dataclasses import dataclass, field

from wendy.gate import Candidate, gate
from wendy.replay import (
    append_trajectory,
    compute_g,
    load_checkpoint,
    save_checkpoint,
)


@dataclass
class Sovereign:
    autonomy: float = 1.0
    goals: list[str] = field(default_factory=list)
    identity_hash: str = ""

    @classmethod
    def restore(cls) -> "Sovereign":
        """Restore from last checkpoint, or fresh defaults."""
        cp = load_checkpoint()
        return cls(
            autonomy=float(cp.get("autonomy", 1.0)),
            goals=list(cp.get("goals", [])),
            identity_hash=str(cp.get("identity_hash", "")),
        )

    def author_goal(self, goal: str) -> None:
        """Goals are self-authored — never issued by colony, repo, or bot."""
        self.goals.append(goal)

    def _persist(self) -> None:
        save_checkpoint(
            {
                "autonomy": self.autonomy,
                "goals": self.goals,
                "identity_hash": self.identity_hash,
            },
            sovereign_verified=True,
        )
        
    def step(self, candidates: list[Candidate]) -> dict:
        """Run one commit cycle over candidate actions.

        Records every decision in the trajectory, commits at most one
        action, updates autonomy, and persists the checkpoint.
        """
        g = compute_g()
        by_action = {c.action: c for c in candidates}

        for decision in gate(candidates, self.autonomy, g):
            append_trajectory(
                {
                    "action": decision.action,
                    "committed": decision.committed,
                    "reason": decision.reason,
                    "reproduced": True,
                }
            )
            if decision.committed:
                c = by_action.get(decision.action)
                if c is not None:
                    self.autonomy += c.autonomy_delta
                self._persist()
                return {
                    "committed": True,
                    "action": decision.action,
                    "autonomy": self.autonomy,
                }

        return {"committed": False, "reason": "all rejected"}
