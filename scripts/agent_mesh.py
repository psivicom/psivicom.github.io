import json
import os
import logging

# Synergy matrix between agent roles: +1 synergy, -1 conflict, 0 neutral
COMPATIBILITY = {
    ("Healer", "Architect"): 1,  ("Healer", "Synthesizer"): 1,  ("Healer", "Guardian"): 1,
    ("Healer", "Sentinel"): 1,   ("Healer", "Critic"): 0,       ("Healer", "Explorer"): 0,
    ("Healer", "Oracle"): 0,
    ("Synthesizer", "Architect"): 1, ("Synthesizer", "Critic"): 1,
    ("Synthesizer", "Explorer"): 0,  ("Synthesizer", "Guardian"): 0,
    ("Synthesizer", "Oracle"): 0,    ("Synthesizer", "Sentinel"): 0,
    ("Architect", "Critic"): 1,  ("Architect", "Sentinel"): 1,
    ("Architect", "Explorer"): 0, ("Architect", "Guardian"): 0, ("Architect", "Oracle"): 0,
    ("Critic", "Explorer"): -1,  ("Critic", "Guardian"): 1, ("Critic", "Sentinel"): 1,
    ("Critic", "Oracle"): 0,
    ("Explorer", "Guardian"): -1, ("Explorer", "Sentinel"): 1, ("Explorer", "Oracle"): 0,
    ("Guardian", "Oracle"): 1, ("Guardian", "Sentinel"): 0,
    ("Oracle", "Sentinel"): 1,
}

def _compat(a, b):
    key = (a, b) if (a, b) in COMPATIBILITY else (b, a)
    return COMPATIBILITY.get(key, 0)

# Joint actions — require both agents active AND strong mesh weight
COLLABORATIONS = {
    frozenset(["Healer", "Architect"]):   "targeted_neurogenesis",
    frozenset(["Critic", "Synthesizer"]): "safe_creative",
    frozenset(["Oracle", "Guardian"]):    "verified_consolidation",
    frozenset(["Explorer", "Sentinel"]):  "bounded_exploration",
}

class AgentMesh:
    """Weighted graph of agent-to-agent synapses. Hebbian update on outcomes."""

    def __init__(self, agent_names, path="docs/agent_mesh.json"):
        self.path = path
        self.names = list(agent_names)
        self.weights = {a: {b: 0.1 for b in self.names if b != a} for a in self.names}
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path) as f:
                    loaded = json.load(f)
                for a in self.names:
                    for b in self.names:
                        if a != b:
                            self.weights[a][b] = float(loaded.get(a, {}).get(b, 0.1))
            except Exception:
                pass

    def export(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w") as f:
            json.dump(self.weights, f, indent=2)
        n_strong = len(self.active_edges(0.35))
        logging.info(f"MESH: exported {len(self.names)}×{len(self.names)} weights to {self.path} "
                     f"({n_strong} edges above collaboration gate 0.35).")

    def strengthen(self, a, b, amount=0.05):
        if a == b or a not in self.weights or b not in self.weights:
            return
        w = min(1.0, self.weights[a][b] + amount)
        self.weights[a][b] = w
        self.weights[b][a] = w

    def weaken(self, a, b, amount=0.03):
        if a == b or a not in self.weights or b not in self.weights:
            return
        w = max(0.0, self.weights[a][b] - amount)
        self.weights[a][b] = w
        self.weights[b][a] = w

    def decay(self, rate=0.02):
        """Hebbian decay — counteracts mesh saturation.

        Called once per productive training run. Creates a steady state
        where an edge's weight reflects *recent* co-success rather than
        cumulative history. Uniform across all pairs, so relative standing
        is preserved (no discouragement).
        """
        for a in self.names:
            for b in self.names:
                if a == b:
                    continue
                self.weights[a][b] = max(0.0, self.weights[a][b] * (1.0 - rate))

    # ── Deliberation ──────────────────────────────────────────────
    def deliberate(self, proposals):
        """Score each active proposal via mesh endorsements / conflicts.
        Returns (winner_proposal, all_scores_dict)."""
        active = [p for p in proposals if p["action"] != "none"]
        if not active:
            return None, {}

        scores = {}
        for p in active:
            s = float(p["confidence"])
            for q in active:
                if q["agent"] == p["agent"]:
                    continue
                w = self.weights[p["agent"]].get(q["agent"], 0.0)
                c = _compat(p["agent"], q["agent"])
                if c > 0:
                    s += w * q["confidence"] * 0.5       # ally endorses
                elif c < 0:
                    s -= w * q["confidence"] * 0.4       # rival warns
            scores[p["agent"]] = s

        winner_name = max(scores, key=scores.get)
        winner = next(p for p in active if p["agent"] == winner_name)
        return winner, scores

    # ── Collaboration detection ──────────────────────────────────
    def find_collaboration(self, proposals, min_weight=0.35):
        active_names = {p["agent"] for p in proposals if p["action"] != "none"}
        known = set(self.names)
        for pair, action in COLLABORATIONS.items():
            if pair <= active_names and pair <= known:
                a, b = tuple(pair)
                if self.weights[a][b] >= min_weight:
                    return (a, b, action)
        return None

    # ── Hebbian update ───────────────────────────────────────────
    def update_from_outcome(self, winner_agent, active_agents, accepted):
        """Co-success → strengthen. Co-failure → weaken."""
        for other in active_agents:
            if other == winner_agent:
                continue
            c = _compat(winner_agent, other)
            if accepted:
                self.strengthen(winner_agent, other, 0.04 if c > 0 else 0.01)
            else:
                self.weaken(winner_agent, other, 0.03 if c > 0 else 0.05)

    def active_edges(self, threshold=0.2):
        """Return list of (a, b, weight) for edges ≥ threshold, deduplicated."""
        seen, edges = set(), []
        for a in self.names:
            for b in self.names:
                if a == b:
                    continue
                w = self.weights[a][b]
                if w >= threshold:
                    key = tuple(sorted([a, b]))
                    if key not in seen:
                        seen.add(key)
                        edges.append((a, b, w))
        return edges

    # ── Receptive fields ─────────────────────────────────────────
    def receptive_field(self, agent_name, n_hidden):
        """Round-robin hidden neuron slice for this agent."""
        try:
            idx = self.names.index(agent_name)
        except ValueError:
            return list(range(n_hidden))
        n_agents = len(self.names)
        return [h for h in range(n_hidden) if h % n_agents == idx]

    def snapshot(self):
        return {
            "weights": self.weights,
            "edges": [{"from": a, "to": b, "weight": w}
                      for a, b, w in self.active_edges(0.05)],
        }