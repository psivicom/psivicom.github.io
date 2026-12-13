"""CORTEX — hierarchical predictive coding network.

Each layer predicts the activity of the layer below. Prediction errors
flow up. Activities descend on precision-weighted free energy. Weights
update by local Hebbian rule — no backprop, no loss function, no gate.

Per-layer precision is LEARNED: each layer predicts its own future
error magnitude, and precision = inverse of that prediction. This is
the second-order loop that makes the cortex adaptive rather than
merely plastic.

Runs continuously. Every observation is a training step. No batches,
no epochs, no sleep phase.

Fully seeded: pass `seed` to __init__ for reproducible weight init.
"""
from __future__ import annotations
import numpy as np


class Cortex:
    def __init__(self, dims, lr=0.01, inference_steps=4, act_lr=0.15,
                 seed=0):
        self.rng = np.random.default_rng(seed)
        self.dims = list(dims)
        L = len(dims) - 1                         # number of weight matrices
        self.Ws = [self.rng.standard_normal((dims[i], dims[i + 1])) * 0.1
                   for i in range(L)]
        self.precs = [1.0] * L                    # precision per layer (learned)
        self.prec_preds = [1.0] * L               # prediction of future error
        self.xs = [np.zeros(d) for d in dims]     # activity per level
        self.epss = [np.zeros(d) for d in dims]   # prediction error per level
        self.lr = lr
        self.inference_steps = inference_steps
        self.act_lr = act_lr
        self.L = L
        self.fe_history = []
        self.prec_history = []

    def infer(self, x_input):
        self.xs[0] = np.asarray(x_input, dtype=float).copy()
        for _ in range(self.inference_steps):
            # Top-down prediction and error at each layer
            for i in range(self.L):
                pred = np.tanh(self.Ws[i] @ self.xs[i + 1])
                self.epss[i] = self.xs[i] - pred
            self.epss[self.L] = np.zeros(self.dims[self.L])
            # Activity descent on free energy (levels 1..L)
            for i in range(1, self.L + 1):
                err_own = (-self.precs[i] * self.epss[i]
                           if i < self.L else 0.0)
                err_above = self.precs[i - 1] * (self.Ws[i - 1].T @ self.epss[i - 1])
                self.xs[i] = self.xs[i] + self.act_lr * (err_own + err_above)

    def learn(self):
        for i in range(self.L):
            dW = -self.lr * self.precs[i] * np.outer(self.epss[i], self.xs[i + 1])
            self.Ws[i] += dW
            n = np.linalg.norm(self.Ws[i])
            if n > 10.0:
                self.Ws[i] *= 10.0 / n
            # LEARNED PRECISION: predict own future error, invert
            err_mag = float(np.mean(self.epss[i] ** 2))
            self.prec_preds[i] = 0.99 * self.prec_preds[i] + 0.01 * err_mag
            self.precs[i] = 1.0 / (self.prec_preds[i] + 1e-3)

    def free_energy(self):
        return float(sum(self.precs[i] * np.mean(self.epss[i] ** 2)
                         for i in range(self.L)))

    def top_representation(self):
        return self.xs[-1].copy()

    def step(self, x_input):
        self.infer(x_input)
        fe = self.free_energy()
        self.learn()
        self.fe_history.append(fe)
        self.prec_history.append(list(self.precs))
        return fe

    def predict_next(self):
        return np.tanh(self.Ws[0] @ self.xs[1])
