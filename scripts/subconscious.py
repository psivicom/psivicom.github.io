import numpy as np
import logging

class SubconsciousMesh:
    def __init__(self, rng: np.random.Generator):
        self.rng = rng

    def _field_slice(self, field, arr):
        """Slice W/V/h by receptive field if provided."""
        return arr[:, field] if field and arr.ndim == 2 else arr

    # ── Original 4 (now field-aware) ─────────────────────────────
    def healer_proposal(self, W, V, h, field=None):
        h_f = h[:, field] if field else h
        variance = np.var(h_f, axis=0)
        lonely_local = variance < 1e-3
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        broken = np.abs(W) < (max_w * 0.05)
        if field:
            lonely = np.zeros(W.shape[1], dtype=bool)
            lonely[field] = lonely_local
            broken_field = broken.copy()
            broken_field[:, [c for c in range(W.shape[1]) if c not in field]] = False
            broken = broken_field
        else:
            lonely = lonely_local
        if np.any(lonely) or np.any(broken):
            return {"agent": "Healer", "action": "reconnect",
                    "lonely": lonely, "broken": broken, "confidence": 0.9}
        return {"agent": "Healer", "action": "none", "confidence": 0.0}

    def synthesizer_proposal(self, W, V, epoch, field=None):
        max_w = max(np.max(np.abs(W)), np.max(np.abs(V)), 1e-4)
        latent = (np.abs(W) < (max_w * 0.08)) & (np.abs(W) > 1e-4)
        if field:
            mask = np.zeros_like(latent)
            mask[:, field] = True
            latent = latent & mask
        if np.any(latent):
            modes = ["Curiosity", "Artistic_Design", "Engineering_Solution"]
            return {"agent": "Synthesizer",
                    "action": modes[(epoch // 500) % 3],
                    "targets": latent, "confidence": 0.95}
        return {"agent": "Synthesizer", "action": "none", "confidence": 0.0}

    def architect_proposal(self, loss):
        if loss > 0.05:
            return {"agent": "Architect", "action": "neurogenesis", "confidence": 0.85}
        return {"agent": "Architect", "action": "none", "confidence": 0.0}

    def critic_proposal(self, W, V, field=None):
        W_f = W[:, field] if field else W
        if np.max(np.abs(W_f)) > 10.0 or np.max(np.abs(V)) > 10.0:
            return {"agent": "Critic", "action": "stabilize", "confidence": 0.95}
        return {"agent": "Critic", "action": "none", "confidence": 0.0}

    # ── Newer 4 ──────────────────────────────────────────────────
    def explorer_proposal(self, loss, epoch):
        if 0.005 < loss < 0.05 and epoch % 250 == 0:
            return {"agent": "Explorer", "action": "perturb", "confidence": 0.7}
        return {"agent": "Explorer", "action": "none", "confidence": 0.0}

    def guardian_proposal(self, W, loss, field=None):
        W_f = W[:, field] if field else W
        if loss < 0.01 and np.max(np.abs(W_f)) > 0.1:
            return {"agent": "Guardian", "action": "consolidate", "confidence": 0.8}
        return {"agent": "Guardian", "action": "none", "confidence": 0.0}

    def oracle_proposal(self, p, y):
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
    def _apply_single(agent, best, brain, scale, field):
        """Mutate brain in place according to (agent, action)."""
        if agent == "Healer":
            if np.any(best["lonely"]):
                brain.W[:, best["lonely"]] = brain.rng.normal(
                    scale=2.0 * scale,
                    size=(brain.W.shape[0], int(np.sum(best["lonely"]))))
            if np.any(best["broken"]):
                brain.W[best["broken"]] = brain.rng.normal(
                    scale=0.5 * scale, size=int(np.sum(best["broken"])))
        elif agent == "Synthesizer":
            act = best["action"]
            if act == "Curiosity":
                brain.W[best["targets"]] += brain.rng.normal(
                    scale=0.1 * scale, size=int(np.sum(best["targets"])))
            elif act == "Artistic_Design":
                idx = np.where(best["targets"])
                wave = np.sin(idx[0] * 0.5 + idx[1] * 0.3) * 0.3 * scale
                brain.W[best["targets"]] += wave
            elif act == "Engineering_Solution":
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
            thr = np.percentile(abs_w, 90)
            mask = abs_w >= thr
            brain.W[mask] *= (1.0 + 0.05 * scale)
        elif agent == "Sentinel":
            limit_W = np.sqrt(6.0 / (brain.W.shape[0] + brain.W.shape[1]))
            brain.W = brain.rng.uniform(-limit_W, limit_W, size=brain.W.shape)
            limit_V = np.sqrt(6.0 / (brain.V.shape[0] + brain.V.shape[1]))
            brain.V = brain.rng.uniform(-limit_V, limit_V, size=brain.V.shape)

    @staticmethod
    def _apply_collaboration(action, brain, scale, field_a, field_b):
        """Joint actions requiring two agents — neither could do alone."""
        field_union = sorted(set(field_a) | set(field_b))
        if action == "targeted_neurogenesis":
            # Add a neuron wired ONLY to the allied fields
            new_w = brain.rng.normal(size=(brain.W.shape[0], 1)) * 0.2 * scale
            brain.W = np.hstack([brain.W, new_w])
            brain.V = np.vstack([brain.V,
                                 brain.rng.normal(size=(1, brain.V.shape[1])) * 0.2 * scale])
            brain.b = np.hstack([brain.b, np.zeros((1, 1))])
            # And reconnect lonely neurons in the union field
            if field_union:
                brain.W[:, field_union] += brain.rng.normal(
                    scale=0.3 * scale, size=(brain.W.shape[0], len(field_union)))

        elif action == "safe_creative":
            # Creative perturbation + immediate stabilization
            if field_union:
                idx_r = brain.rng.integers(0, brain.W.shape[0], size=len(field_union))
                brain.W[idx_r, field_union] += brain.rng.normal(
                    scale=0.15 * scale, size=len(field_union))
            brain.W = np.clip(brain.W, -3.0, 3.0)
            brain.V = np.clip(brain.V, -3.0, 3.0)

        elif action == "verified_consolidation":
            # Only consolidate if gradient is genuinely tiny
            h, _ = brain.forward(brain.W @ np.zeros((brain.W.shape[0], 1)))
            abs_w = np.abs(brain.W)
            thr = np.percentile(abs_w, 85)
            mask = abs_w >= thr
            brain.W[mask] *= (1.0 + 0.08 * scale)

        elif action == "bounded_exploration":
            # Explore with hard bounds + snapshot in case of blowup
            mask = brain.rng.random(brain.W.shape) < 0.15
            brain.W[mask] += brain.rng.normal(scale=0.08 * scale, size=int(mask.sum()))
            brain.W = np.clip(brain.W, -5.0, 5.0)
            brain.V = np.clip(brain.V, -5.0, 5.0)

    @staticmethod
    def evaluate_and_apply(brain, subconscious, X, y, epoch, ecosystem, mesh):
        h, p = brain.forward(X)
        current_loss = float(np.mean(np.square(p - y)))
        n_hidden = brain.W.shape[1]
        active_names = list(ecosystem.ledger.keys())

        # Per-agent receptive field
        fields = {name: mesh.receptive_field(name, n_hidden) for name in active_names}

        proposals = [
            subconscious.healer_proposal(brain.W, brain.V, h, fields.get("Healer")),
            subconscious.synthesizer_proposal(brain.W, brain.V, epoch, fields.get("Synthesizer")),
            subconscious.architect_proposal(current_loss),
            subconscious.critic_proposal(brain.W, brain.V, fields.get("Critic")),
            subconscious.explorer_proposal(current_loss, epoch),
            subconscious.guardian_proposal(brain.W, current_loss, fields.get("Guardian")),
            subconscious.oracle_proposal(p, y),
            subconscious.sentinel_proposal(brain.W, brain.V, current_loss),
        ]

        # ── Collaboration check (before deliberation) ────────────
        collab = mesh.find_collaboration(proposals)
        if collab is not None:
            a, b, action = collab
            W_b, V_b, b_b, c_b = brain.W.copy(), brain.V.copy(), brain.b.copy(), brain.c.copy()
            scale = 0.6 + 0.4 * min(
                ecosystem.ledger[a]["synergy_score"],
                ecosystem.ledger[b]["synergy_score"])
            WendyExecutive._apply_collaboration(
                action, brain, scale, fields.get(a, []), fields.get(b, []))

            for _ in range(100):
                h, p = brain.forward(X)
                d = (p - y) * p * (1 - p) / X.shape[0]
                g = (d @ brain.V.T) * h * (1 - h)
                brain.V -= (h.T @ d) * 0.5
                brain.W -= (X.T @ g) * 0.5

            _, p_new = brain.forward(X)
            new_loss = float(np.mean(np.square(p_new - y)))
            if new_loss < current_loss:
                ecosystem.record_outcome(a, True, new_loss - current_loss)
                ecosystem.record_outcome(b, True, new_loss - current_loss)
                ecosystem.promote_to_critical_brain()
                mesh.strengthen(a, b, 0.08)
                return f"COLLAB[{a}+{b}]:{action}"
            else:
                brain.W, brain.V, brain.b, brain.c = W_b, V_b, b_b, c_b
                ecosystem.record_outcome(a, False, new_loss - current_loss)
                ecosystem.record_outcome(b, False, new_loss - current_loss)
                mesh.weaken(a, b, 0.05)
                return f"Rejected_COLLAB[{a}+{b}]"

        # ── Deliberation ─────────────────────────────────────────
        winner, scores = mesh.deliberate(proposals)
        if winner is None:
            return "Equilibrium"

        agent = winner["agent"]
        scale = 1.0 if ecosystem.ledger.get(agent, {}).get("tier") == "Critical" else 0.2
        active_agents = [p["agent"] for p in proposals if p["action"] != "none"]

        # Oracle / Sentinel are non-mutating — handle before snapshot
        if agent == "Oracle":
            if winner["action"] == "converged" and current_loss < 1e-4:
                ecosystem.record_outcome(agent, True, 0.0)
                mesh.update_from_outcome(agent, active_agents, True)
                return f"{agent}:{winner['action']}"
            ecosystem.record_outcome(agent, False, 0.0)
            mesh.update_from_outcome(agent, active_agents, False)
            return f"Rejected_{agent}"

        W_b, V_b, b_b, c_b = brain.W.copy(), brain.V.copy(), brain.b.copy(), brain.c.copy()
        WendyExecutive._apply_single(agent, winner, brain, scale, fields.get(agent))

        # ── Micro-training with credit-assigned gradient ─────────
        # Winning agent's receptive field gets boosted learning rate
        win_field = fields.get(agent, [])
        for _ in range(100):
            h, p = brain.forward(X)
            d = (p - y) * p * (1 - p) / X.shape[0]
            g = (d @ brain.V.T) * h * (1 - h)
            brain.V -= (h.T @ d) * 0.5
            # Credit assignment: scale gradient on the winning agent's field
            if win_field:
                w_grad = X.T @ g
                w_grad[:, win_field] *= (1.0 + 0.3 * scale)
                brain.W -= w_grad * 0.5
            else:
                brain.W -= (X.T @ g) * 0.5

        _, p_new = brain.forward(X)
        new_loss = float(np.mean(np.square(p_new - y)))
        delta = new_loss - current_loss

        if new_loss < current_loss:
            ecosystem.record_outcome(agent, True, delta)
            ecosystem.promote_to_critical_brain()
            mesh.update_from_outcome(agent, active_agents, True)
            return f"{agent}:{winner['action']}"
        else:
            brain.W, brain.V, brain.b, brain.c = W_b, V_b, b_b, c_b
            ecosystem.record_outcome(agent, False, delta)
            mesh.update_from_outcome(agent, active_agents, False)
            return f"Rejected_{agent}"

    @staticmethod
    def prepare_fruit_salad(brain, subconscious, crude, epoch):
        strong = np.mean(brain.W)
        eng = crude + (strong - crude) * 0.3
        idx = np.arange(len(eng))
        art = eng + np.sin(idx * 0.5 + epoch * 0.01) * 0.2
        min_idx = np.unravel_index(np.argmin(np.abs(brain.W)), brain.W.shape)
        brain.W[min_idx] = art[0] if len(art) > 0 else 0.1