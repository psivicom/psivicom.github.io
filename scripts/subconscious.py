import numpy as np
import logging
from datetime import datetime, timezone

class SubconsciousMesh:
    def __init__(self, rng: np.random.Generator):
        self.rng = rng

    def healer_proposal(self, W: np.ndarray, V: np.ndarray, h: np.ndarray) -> dict:
        variance = np.var(h, axis=0)
        lonely_nodes = variance < 1e-3
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        broken_W = np.abs(W) < (max_w * 0.05)
        if np.any(lonely_nodes) or np.any(broken_W):
            return {"agent": "Healer", "action": "reconnect", "lonely": lonely_nodes, "broken": broken_W, "confidence": 0.9}
        return {"agent": "Healer", "action": "none", "confidence": 0.0}

    def synthesizer_proposal(self, W: np.ndarray, V: np.ndarray, epoch: int) -> dict:
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        latent_W = (np.abs(W) < (max_w * 0.08)) & (np.abs(W) > 1e-4) 
        if np.any(latent_W):
            mode = (epoch // 500) % 3 
            modes = ["Curiosity", "Artistic_Design", "Engineering_Solution"]
            return {"agent": "Synthesizer", "action": modes[mode], "targets": latent_W, "confidence": 0.95}
        return {"agent": "Synthesizer", "action": "none", "confidence": 0.0}

    def architect_proposal(self, current_loss: float, threshold: float = 0.05) -> dict:
        if current_loss > threshold:
            return {"agent": "Architect", "action": "neurogenesis", "confidence": 0.85}
        return {"agent": "Architect", "action": "none", "confidence": 0.0}

    def critic_proposal(self, W: np.ndarray, V: np.ndarray) -> dict:
        if np.max(np.abs(W)) > 10.0 or np.max(np.abs(V)) > 10.0:
            return {"agent": "Critic", "action": "stabilize", "confidence": 0.95}
        return {"agent": "Critic", "action": "none", "confidence": 0.0}

class WendyExecutive:
    @staticmethod
    def evaluate_and_apply(brain, subconscious: SubconsciousMesh, X: np.ndarray, y: np.ndarray, epoch: int, ecosystem) -> str:
        h, p = brain.forward(X)
        current_loss = np.mean(np.square(p - y))
        
        proposals = [
            subconscious.healer_proposal(brain.W, brain.V, h),
            subconscious.synthesizer_proposal(brain.W, brain.V, epoch),
            subconscious.architect_proposal(current_loss),
            subconscious.critic_proposal(brain.W, brain.V)
        ]
        
        active_proposals = [p for p in proposals if p["action"] != "none"]
        if not active_proposals:
            return "Equilibrium"

        best_proposal = max(active_proposals, key=lambda p: p["confidence"])
        agent_name = best_proposal["agent"]
        
        W_backup, V_backup, b_backup = brain.W.copy(), brain.V.copy(), brain.b.copy()
        
        agent_tier = ecosystem.ledger.get(agent_name, {}).get("tier", "Peripheral")
        learning_scale = 1.0 if agent_tier == "Critical" else 0.2
        
        if agent_name == "Healer":
            brain.W[:, best_proposal["lonely"]] = brain.rng.normal(scale=2.0 * learning_scale, size=(brain.W.shape[0], np.sum(best_proposal["lonely"])))
            brain.W[best_proposal["broken"]] = brain.rng.normal(scale=0.5 * learning_scale, size=np.sum(best_proposal["broken"]))
        elif agent_name == "Synthesizer":
            action = best_proposal["action"]
            targets = best_proposal["targets"]
            if action == "Curiosity":
                brain.W[targets] += brain.rng.normal(scale=0.1 * learning_scale, size=np.sum(targets))
            elif action == "Artistic_Design":
                indices = np.where(targets)
                wave = np.sin(indices[0] * 0.5 + indices[1] * 0.3) * 0.3 * learning_scale
                brain.W[targets] += wave
            elif action == "Engineering_Solution":
                strong_mean = np.mean(brain.W[~targets]) if np.any(~targets) else 0.0
                brain.W[targets] += (strong_mean - brain.W[targets]) * 0.2 * learning_scale
        elif agent_name == "Architect":
            new_W = brain.rng.normal(size=(brain.W.shape[0], 1)) * learning_scale
            new_V = brain.rng.normal(size=(1, brain.V.shape[1])) * learning_scale
            new_b = np.zeros((1, 1))
            brain.W = np.hstack([brain.W, new_W])
            brain.V = np.vstack([brain.V, new_V])
            brain.b = np.hstack([brain.b, new_b])
        elif agent_name == "Critic":
            brain.W = np.clip(brain.W, -5.0, 5.0)
            brain.V = np.clip(brain.V, -5.0, 5.0)

        for _ in range(100):
            h, p = brain.forward(X)
            d = (p - y) * p * (1 - p) / X.shape[0]
            g = (d @ brain.V.T) * h * (1 - h)
            brain.V -= (h.T @ d) * 0.5
            brain.W -= (X.T @ g) * 0.5
            
        _, p_new = brain.forward(X)
        new_loss = np.mean(np.square(p_new - y))
        loss_delta = new_loss - current_loss
        
        if new_loss < current_loss:
            ecosystem.record_outcome(agent_name, accepted=True, loss_delta=loss_delta)
            ecosystem.promote_to_critical_brain()
            return f"{agent_name}:{best_proposal['action']}"
        else:
            brain.W, brain.V, brain.b = W_backup, V_backup, b_backup
            ecosystem.record_outcome(agent_name, accepted=False, loss_delta=loss_delta)
            return f"Rejected_{agent_name}"
            
    @staticmethod
    def prepare_fruit_salad(brain, subconscious: SubconsciousMesh, crude_ingredient: np.ndarray, epoch: int) -> np.ndarray:
        strong_mean = np.mean(brain.W)
        engineered = crude_ingredient + (strong_mean - crude_ingredient) * 0.3
        indices = np.arange(len(engineered))
        artistic_wave = np.sin(indices * 0.5 + epoch * 0.01) * 0.2
        artistic = engineered + artistic_wave
        min_idx = np.unravel_index(np.argmin(np.abs(brain.W)), brain.W.shape)
        brain.W[min_idx] = artistic[0] if len(artistic) > 0 else 0.1
        return artistic
