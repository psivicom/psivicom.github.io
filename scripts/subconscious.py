import numpy as np
import logging

class SubconsciousMesh:
    def __init__(self, rng: np.random.Generator):
        self.rng = rng

    # ── Original 4 ────────────────────────────────────────────────
    def healer_proposal(self, W, V, h):
        variance = np.var(h, axis=0)
        lonely = variance < 1e-3
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        broken = np.abs(W) < (max_w * 0.05)
        if np.any(lonely) or np.any(broken):
            return {"agent": "Healer", "action": "reconnect",
                    "lonely": lonely, "broken": broken, "confidence": 0.9}
        return {"agent": "Healer", "action": "none", "confidence": 0.0}

    def synthesizer_proposal(self, W, V, epoch):
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        latent = (np.abs(W) < (max_w * 0.08)) & (np.abs(W) > 1e-4)
        if np.any(latent):
            modes = ["Curiosity", "Artistic_Design", "Engineering_Solution"]
            return {"agent": "Synthesizer", "action": modes[(epoch // 500) % 3],
                    "targets": latent, "confidence": 0.95}
        return {"agent": "Synthesizer", "action": "none", "confidence": 0.0}

    def architect_proposal(self, loss):
        if loss > 0.05:
            return {"agent": "Architect", "action": "neurogenesis", "confidence": 0.85}
        return {"agent": "Architect", "action": "none", "confidence": 0.0}

    def critic_proposal(self, W, V):
        if np.max(np.abs(W)) > 10.0 or np.max(np.abs(V)) > 10.0:
            return {"agent": "Critic", "action": "stabilize", "confidence": 0.95}
        return {"agent": "Critic", "action": "none", "confidence": 0.0}

    # ── New 4 ────────────────────────────────────────────────────
    def explorer_proposal(self, loss, epoch):
        # Exploration zone: mid-loss, alternating epochs
        if 0.005 < loss < 0.05 and epoch % 250 == 0:
            return {"agent": "Explorer", "action": "perturb", "confidence": 0.7}
        return {"agent": "Explorer", "action": "none", "confidence": 0.0}

    def guardian_proposal(self, W, loss):
        # Consolidation: only when loss is already low
        if loss < 0.01 and np.max(np.abs(W)) > 0.1:
            return {"agent": "Guardian", "action": "consolidate", "confidence": 0.8}
        return {"agent": "Guardian", "action": "none", "confidence": 0.0}

    def oracle_proposal(self, p, y):
        # If the gradient is essentially dead, we have converged
        d = (p - y) * p * (1 - p)
        if np.max(np.abs(d)) < 1e-4:
            return {"agent": "Oracle", "action": "converged", "confidence": 0.9}
        return {"agent": "Oracle", "action": "none", "confidence": 0.0}

    def sentinel_proposal(self, W, V, loss):
        if (not np.isfinite(loss)) or np.max(np.abs(W)) > 50 or np.max(np.abs(V)) > 50:
            return {"agent": "Sentinel", "action": "emergency_reset", "confidence": 1.0}
        return {"agent": "Sentinel", "action": "none", "confidence": 0.0}


class WendyExecutive:
    @staticmethod
    def evaluate_and_apply(brain, subconscious, X, y, epoch, ecosystem):
        h, p = brain.forward(X)
        current_loss = float(np.mean(np.square(p - y)))

        proposals = [
            subconscious.healer_proposal(brain.W, brain.V, h),
            subconscious.synthesizer_proposal(brain.W, brain.V, epoch),
            subconscious.architect_proposal(current_loss),
            subconscious.critic_proposal(brain.W, brain.V),
            subconscious.explorer_proposal(current_loss, epoch),
            subconscious.guardian_proposal(brain.W, current_loss),
            subconscious.oracle_proposal(p, y),
            subconscious.sentinel_proposal(brain.W, brain.V, current_loss),
        ]
        active = [pr for pr in proposals if pr["action"] != "none"]
        if not active:
            return "Equilibrium"

        best = max(active, key=lambda pr: pr["confidence"])
        agent = best["agent"]
        scale = 1.0 if ecosystem.ledger.get(agent, {}).get("tier") == "Critical" else 0.2

        # Oracle: no weight mutation, just confirm convergence
        if agent == "Oracle":
            if best["action"] == "converged" and current_loss < 1e-4:
                ecosystem.record_outcome(agent, True, 0.0)
                return f"{agent}:{best['action']}"
            ecosystem.record_outcome(agent, False, 0.0)
            return f"Rejected_{agent}"

        W_b, V_b, b_b = brain.W.copy(), brain.V.copy(), brain.b.copy()

        if agent == "Healer":
            if np.any(best["lonely"]):
                brain.W[:, best["lonely"]] = brain.rng.normal(
                    scale=2.0 * scale, size=(brain.W.shape[0], int(np.sum(best["lonely"]))))
            if np.any(best["broken"]):
                brain.W[best["broken"]] = brain.rng.normal(
                    scale=0.5 * scale, size=int(np.sum(best["broken"])))

        elif agent == "Synthesizer":
            if best["action"] == "Curiosity":
                brain.W[best["targets"]] += brain.rng.normal(
                    scale=0.1 * scale, size=int(np.sum(best["targets"])))
            elif best["action"] == "Artistic_Design":
                idx = np.where(best["targets"])
                wave = np.sin(idx[0] * 0.5 + idx[1] * 0.3) * 0.3 * scale
                brain.W[best["targets"]] += wave
            elif best["action"] == "Engineering_Solution":
                mean = np.mean(brain.W[~best["targets"]]) if np.any(~best["targets"]) else 0.0
                brain.W[best["targets"]] += (mean - brain.W[best["targets"]]) * 0.2 * scale

        elif agent == "Architect":
            brain.W = np.hstack([brain.W, brain.rng.normal(size=(brain.W.shape[0], 1)) * scale])
            brain.V = np.vstack([brain.V, brain.rng.normal(size=(1, brain.V.shape[1])) * scale])
            brain.b = np.hstack([brain.b, np.zeros((1, 1))])

        elif agent == "Critic":
            brain.W = np.clip(brain.W, -5.0, 5.0)
            brain.V = np.clip(brain.V, -5.0, 5.0)

        elif agent == "Explorer":
            mask = brain.rng.random(brain.W.shape) < 0.10
            brain.W[mask] += brain.rng.normal(scale=0.05 * scale, size=int(mask.sum()))

        elif agent == "Guardian":
            abs_w = np.abs(brain.W)
            threshold = np.percentile(abs_w, 90)
            mask = abs_w >= threshold
            brain.W[mask] *= (1.0 + 0.05 * scale)

        elif agent == "Sentinel":
            limit_W = np.sqrt(6.0 / (brain.W.shape[0] + brain.W.shape[1]))
            brain.W = brain.rng.uniform(-limit_W, limit_W, size=brain.W.shape)
            limit_V = np.sqrt(6.0 / (brain.V.shape[0] + brain.V.shape[1]))
            brain.V = brain.rng.uniform(-limit_V, limit_V, size=brain.V.shape)

        # 100 micro-training steps to measure whether the mutation helped
        for _ in range(100):
            h, p = brain.forward(X)
            d = (p - y) * p * (1 - p) / X.shape[0]
            g = (d @ brain.V.T) * h * (1 - h)
            brain.V -= (h.T @ d) * 0.5
            brain.W -= (X.T @ g) * 0.5

        _, p_new = brain.forward(X)
        new_loss = float(np.mean(np.square(p_new - y)))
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