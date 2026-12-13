"""ACTIVE INFERENCE — Wendy's attention and action selection.

Expected free energy = pragmatic (want predictable) + epistemic (want
to learn). No reward function. The drive to explore comes from the
epistemic term.

Fully seeded: pass `seed` to ActiveInference for reproducible forward
model init.
"""
from __future__ import annotations
import numpy as np


class ForwardModel:
    """Predicts next observation given current observation + action."""
    def __init__(self, obs_dim, n_actions, lr=0.01, seed=0):
        self.rng = np.random.default_rng(seed)
        self.W = self.rng.standard_normal((obs_dim + n_actions, obs_dim)) * 0.01
        self.lr = lr
        self.n_actions = n_actions
        self.obs_dim = obs_dim

    def _feat(self, obs, a_idx):
        onehot = np.zeros(self.n_actions)
        onehot[a_idx] = 1.0
        return np.concatenate([obs, onehot])

    def predict(self, obs, a_idx):
        return np.tanh(self._feat(obs, a_idx) @ self.W)

    def update(self, obs, a_idx, next_obs):
        x = self._feat(obs, a_idx)
        pred = np.tanh(x @ self.W)
        grad = np.outer(x, (next_obs - pred) * (1 - pred ** 2))
        self.W += self.lr * grad


class ActiveInference:
    def __init__(self, cortex, n_actions, obs_dim, beta_prag=1.0,
                 beta_epi=0.5, seed=0):
        self.cortex = cortex
        self.n_actions = n_actions
        self.obs_dim = obs_dim
        self.beta_prag = beta_prag
        self.beta_epi = beta_epi
        self.fwd = ForwardModel(obs_dim, n_actions, seed=seed)
        self.last_obs = np.zeros(obs_dim)
        self.last_action = 0

    def select_action(self, current_obs):
        fe_scores = np.zeros(self.n_actions)
        saved_xs = [x.copy() for x in self.cortex.xs]
        saved_epss = [e.copy() for e in self.cortex.epss]
        for a in range(self.n_actions):
            pred_obs = self.fwd.predict(current_obs, a)
            self.cortex.infer(pred_obs)
            fe_prag = self.cortex.free_energy()
            epi = float(np.mean(self.cortex.epss[0] ** 2))
            fe_scores[a] = self.beta_prag * fe_prag - self.beta_epi * epi
        self.cortex.xs = saved_xs
        self.cortex.epss = saved_epss
        return int(np.argmin(fe_scores))

    def observe_transition(self, obs, a, next_obs):
        self.fwd.update(obs, a, next_obs)
