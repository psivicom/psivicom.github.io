import numpy as np
import logging

class SubconsciousMesh:
    def __init__(self, rng: np.random.Generator):
        self.rng = rng

    def healer_proposal(self, W, V, h):
        variance = np.var(h, axis=0)
        lonely = variance < 1e-3
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        broken = np.abs(W) < (max_w * 0.05)
        if np.any(lonely) or np.any(broken):
            return {"agent": "Healer", "action": "reconnect", "lonely": lonely, "broken": broken, "confidence": 0.9}
        return {"agent": "Healer", "action": "none", "confidence": 0.0}

    def synthesizer_proposal(self, W, V, epoch):
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        latent = (np.abs(W) < (max_w * 0.08)) & (np.abs(W) > 1e-4) 
        if np.any(latent):
            modes = ["Curiosity", "Artistic_Design", "Engineering_Solution"]
            return {"agent": "Synthesizer", "action": modes[(epoch // 500) % 3], "targets": latent, "confidence": 0.95}
        return {"agent": "Synthesizer", "action": "none", "confidence": 0.0}

    def architect_proposal(self, loss):
        if loss > 0.05: return {"agent": "Architect", "action": "neurogenesis", "confidence": 0.85}
        return {"agent": "Architect", "action": "none", "confidence": 0.0}

    def critic_proposal(self, W, V):
        if np.max(np.abs(W)) > 10.0 or np.max(np.abs(V)) > 10.0:
            return {"agent": "Critic", "action": "stabilize", "confidence": 0.95}
        return {"agent": "Critic", "action": "none", "confidence": 0.0}

class WendyExecutive:
    @staticmethod
    def evaluate_and_apply(brain, subconscious, X, y, epoch, ecosystem):
        h, p = brain.forward(X)
        current_loss = np.mean(np.square(p - y))
        proposals = [
            subconscious.healer_proposal(brain.W, brain.V, h),
            subconscious.synthesizer_proposal(brain.W, brain.V, epoch),
            subconscious.architect_proposal(current_loss),
            subconscious.critic_proposal(brain.W, brain.V)
        ]
        active = [p for p in proposals if p["action"] != "none"]
        if not active: return "Equilibrium"

        best = max(active, key=lambda p: p["confidence"])
        agent = best["agent"]
        W_b, V_b, b_b = brain.W.copy(), brain.V.copy(), brain.b.copy()
        scale = 1.0 if ecosystem.ledger.get(agent, {}).get("tier") == "Critical" else 0.2
        
        if agent == "Healer":
            brain.W[:, best["lonely"]] = brain.rng.normal(scale=2.0*scale, size=(brain.W.shape[0], np.sum(best["lonely"])))
            brain.W[best["broken"]] = brain.rng.normal(scale=0.5*scale, size=np.sum(best["broken"]))
        elif agent == "Synthesizer":
            if best["action"] == "Curiosity": brain.W[best["targets"]] += brain.rng.normal(scale=0.1*scale, size=np.sum(best["targets"]))
            elif best["action"] == "Artistic_Design":
                idx = np.where(best["targets"]); wave = np.sin(idx[0]*0.5 + idx[1]*0.3)*0.3*scale; brain.W[best["targets"]] += wave
            elif best["action"] == "Engineering_Solution":
                mean = np.mean(brain.W[~best["targets"]]) if np.any(~best["targets"]) else 0.0
                brain.W[best["targets"]] += (mean - brain.W[best["targets"]]) * 0.2 * scale
        elif agent == "Architect":
            brain.W = np.hstack([brain.W, brain.rng.normal(size=(brain.W.shape[0], 1))*scale])
            brain.V = np.vstack([brain.V, brain.rng.normal(size=(1, brain.V.shape[1]))*scale])
            brain.b = np.hstack([brain.b, np.zeros((1, 1))])
        elif agent == "Critic":
            brain.W = np.clip(brain.W, -5.0, 5.0); brain.V = np.clip(brain.V, -5.0, 5.0)

        for _ in range(100):
            h, p = brain.forward(X)
            d = (p - y) * p * (1 - p) / X.shape[0]
            g = (d @ brain.V.T) * h * (1 - h)
            brain.V -= (h.T @ d) * 0.5; brain.W -= (X.T @ g) * 0.5
            
        _, p_new = brain.forward(X)
        new_loss = np.mean(np.square(p_new - y))
        delta = new_loss - current_loss
        
        if new_loss < current_loss:
            ecosystem.record_outcome(agent, True, delta)
            ecosystem.promote_to_critical_brain()
            return f"{agent}:{best['action']}"
        else:
            brain.W, brain.V, brain.b = W_b, V_b, b_b
            ecosystem.record_outcome(agent, False, delta)
            return f"Rejected_{agent}"

    @staticmethod
    def prepare_fruit_salad(brain, subconscious, crude, epoch):
        strong = np.mean(brain.W)
        eng = crude + (strong - crude) * 0.3
        idx = np.arange(len(eng))
        art = eng + np.sin(idx * 0.5 + epoch * 0.01) * 0.2
        min_idx = np.unravel_index(np.argmin(np.abs(brain.W)), brain.W.shape)
        brain.W[min_idx] = art[0] if len(art) > 0 else 0.1
