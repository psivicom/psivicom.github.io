import numpy as np
import json
import logging
import os
from datetime import datetime, timezone

from subconscious import SubconsciousMesh, WendyExecutive
from ecosystem import AgentEcosystem
from scribe import TheScribe
from circadian import CircadianRhythm
from agent_mesh import AgentMesh

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class WendyBrain:
    def __init__(self, input_size=8, hidden_size=16, output_size=1, seed=32):
        self.rng = np.random.default_rng(seed)
        limit_W = np.sqrt(6.0 / (input_size + hidden_size))
        self.W = self.rng.uniform(-limit_W, limit_W, size=(input_size, hidden_size))
        limit_V = np.sqrt(6.0 / (hidden_size + output_size))
        self.V = self.rng.uniform(-limit_V, limit_V, size=(hidden_size, output_size))
        self.b = np.zeros((1, hidden_size))
        self.c = np.zeros((1, output_size))
        self.last_active_agent = "Initialization"
        self.current_goal = "Mission Critical Signal"
        self.dopamine_level = 0.0
        self.circadian_phase = "Initialization"
        # ── Sentinel rollback state — best loss seen this run ──
        self.best_loss = float('inf')
        self.best_W = None
        self.best_V = None
        self.best_b = None
        self.best_c = None

    @staticmethod
    def sig(z):
        return 1.0 / (1.0 + np.exp(-np.clip(z, -500, 500)))

    def forward(self, X):
        h = self.sig(X @ self.W + self.b)
        p = self.sig(h @ self.V + self.c)
        return h, p

    def train(self, epochs=10000, lr=0.5):
        subconscious = SubconsciousMesh(self.rng)
        ecosystem = AgentEcosystem()
        circadian = CircadianRhythm()
        mesh = AgentMesh(list(ecosystem.ledger.keys()))

        if not circadian.manifest or circadian.manifest.get("consolidation_complete"):
            circadian.morning_triage(self.rng)
            circadian.manifest["consolidation_complete"] = False

        self.circadian_phase = circadian.manifest.get("phase", "unknown")
        target_data = circadian.get_current_target()

        if target_data is None:
            logging.info("CIRCADIAN: Resting/Consolidation phase.")
            # No decay here — rest shouldn't erode learned coalition structure
            mesh.export()
            return 0.0

        X_task, y_task, signal_id = target_data
        self.current_goal = f"Signal {signal_id}"
        logging.info(f"DEEP WORK: Focusing on Signal {signal_id}...")

        for epoch in range(epochs):
            h, p = self.forward(X_task)
            loss_before = np.mean(np.square(p - y_task))
            # ── Best-state tracking for Sentinel rollback ──
            if loss_before < self.best_loss:
                self.best_loss = float(loss_before)
                self.best_W = self.W.copy()
                self.best_V = self.V.copy()
                self.best_b = self.b.copy()
                self.best_c = self.c.copy()
            # ────────────────────────────────────────────────
            if loss_before < 0.001:
                circadian.mark_resolved(signal_id)
                break

            d = (p - y_task) * p * (1 - p) / X_task.shape[0]
            g = (d @ self.V.T) * h * (1 - h)
            self.V -= (h.T @ d) * lr
            self.c -= d.sum(axis=0) * lr
            self.W -= (X_task.T @ g) * lr
            self.b -= g.sum(axis=0) * lr

            _, p_after = self.forward(X_task)
            loss_after = np.mean(np.square(p_after - y_task))
            dopamine = max(0, loss_before - loss_after) * 100
            self.dopamine_level = dopamine
            if dopamine > 0.1:
                self.W += (X_task.T @ h) * dopamine * 0.005
                self.V += (h.T @ p_after) * dopamine * 0.005

            if epoch % 500 == 0 and epoch > 0:
                self.last_active_agent = WendyExecutive.evaluate_and_apply(
                    self, subconscious, X_task, y_task, epoch, ecosystem, mesh
                )

        # ── Productive-run end: decay + persist ──
        mesh.decay()                       # Change #1 — counteracts saturation
        ecosystem.export_ledger()
        mesh.export()
        logging.info(
            f"MESH: {len(mesh.active_edges(0.2))} active edges persisted "
            f"(threshold ≥ 0.2)."
        )
        return self.dopamine_level

    def export_state(self, filepath="brain_state.json"):
        ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        eco = AgentEcosystem()
        mesh = AgentMesh(list(eco.ledger.keys()))
        n_hidden = int(self.W.shape[1])

        agents_snapshot = {
            name: {
                "tier": data["tier"],
                "synergy_score": data["synergy_score"],
                "success": data["success"],
                "failure": data["failure"],
                "role": data.get("role", ""),
                "icon": data.get("icon", "◆"),
                "color": data.get("color", "#ffffff"),
                "receptive_field": mesh.receptive_field(name, n_hidden),
            }
            for name, data in eco.ledger.items()
        }

        state = {
            "timestamp": ts,
            "last_active_agent": self.last_active_agent,
            "current_goal": self.current_goal,
            "dopamine_level": self.dopamine_level,
            "circadian_phase": self.circadian_phase,
            "W": self.W.tolist(), "V": self.V.tolist(),
            "b": self.b.tolist(), "c": self.c.tolist(),
            "architecture": {
                "input": int(self.W.shape[0]),
                "hidden": n_hidden,
                "output": int(self.V.shape[1])
            },
            "agents": agents_snapshot,
            "agent_mesh": mesh.snapshot(),
        }
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2)


if __name__ == "__main__":
    try:
        brain = WendyBrain()
        brain.train()
        brain.export_state()
        TheScribe.document_evolution()
        logging.info("AUTOPOIESIS COMPLETE — state exported.")
    except Exception as e:
        logging.error(f"Critical failure: {e}")
        raise