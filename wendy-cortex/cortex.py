"""CORTEX — hierarchical predictive coding network (v2, stability fixes).

v2 changes from v1 (the run that diverged):
- FIXED sign in weight update: was gradient ascent on FE, now descent.
- Precision clamped to [0.1, 3.0] — prevents the 1000× amplification
  that caused FE=5000 blowups.
- Precision EMA slowed to 0.999 (was 0.99) to prevent oscillation.
- Weight clip tightened to 5.0 (was 10.0) — Frobenius norm.
- lr default 0.002 (was 0.02). 10× reduction.
- Error clip during inference: |eps| <= 3.0, prevents activity divergence.
- Diagnostics: tracks weight norms, raw precision (pre-clamp), activity norm.

The cortex learns by continuous free-energy descent on its own
predictions. No gate, no tutor, no reward — the drive is the
prediction error itself, precision-weighted and bounded.
"""
from __future__ import annotations
import numpy as np


class Cortex:
    PREC_MIN = 0.1
    PREC_MAX = 3.0
    WEIGHT_NORM_MAX = 5.0
    ERR_CLIP = 3.0

    def __init__(self, dims, lr=0.002, inference_steps=4, act_lr=0.08,
                 seed=0):
        self.rng = np.random.default_rng(seed)
        self.dims = list(dims)
        L = len(dims) - 1
        self.Ws = [self.rng.standard_normal((dims[i], dims[i + 1])) * 0.1
                   for i in range(L)]
        self.precs = [1.0] * L
        self.prec_preds = [1.0] * L
        self.xs = [np.zeros(d) for d in dims]
        self.epss = [np.zeros(d) for d in dims]
        self.lr = lr
        self.inference_steps = inference_steps
        self.act_lr = act_lr
        self.L = L
        self.fe_history = []
        self.prec_history = []
        self.diagnostics = {"weight_norm": [], "raw_precision": [],
                            "activity_norm": []}

    def infer(self, x_input):
        self.xs[0] = np.asarray(x_input, dtype=float).copy()
        for _ in range(self.inference_steps):
            for i in range(self.L):
                pred = np.tanh(self.Ws[i] @ self.xs[i + 1])
                self.epss[i] = self.xs[i] - pred
            # Clip error magnitude before it can amplify activity
            for i in range(self.L):
                np.clip(self.epss[i], -self.ERR_CLIP, self.ERR_CLIP,
                        out=self.epss[i])
            self.epss[self.L] = np.zeros(self.dims[self.L])
            for i in range(1, self.L + 1):
                err_own = (-self.precs[i] * self.epss[i]
                           if i < self.L else 0.0)
                err_above = self.precs[i - 1] * (self.Ws[i - 1].T @ self.epss[i - 1])
                self.xs[i] = self.xs[i] + self.act_lr * (err_own + err_above)

    def learn(self):
        raw_prec = []
        weight_norm = []
        for i in range(self.L):
            # FIXED SIGN: +lr, not -lr. Gradient DEScent on free energy.
            dW = self.lr * self.precs[i] * np.outer(self.epss[i], self.xs[i + 1])
            self.Ws[i] += dW
            n = np.linalg.norm(self.Ws[i])
            if n > self.WEIGHT_NORM_MAX:
                self.Ws[i] *= self.WEIGHT_NORM_MAX / n
                n = self.WEIGHT_NORM_MAX
            weight_norm.append(n)

            # LEARNED PRECISION with clamp
            err_mag = float(np.mean(self.epss[i] ** 2))
            self.prec_preds[i] = 0.999 * self.prec_preds[i] + 0.001 * err_mag
            raw = 1.0 / (self.prec_preds[i] + 1e-3)
            raw_prec.append(raw)
            self.precs[i] = float(np.clip(raw, self.PREC_MIN, self.PREC_MAX))

        self.diagnostics["weight_norm"].append(weight_norm)
        self.diagnostics["raw_precision"].append(raw_prec)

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
        self.diagnostics["activity_norm"].append(
            [float(np.mean(np.abs(x))) for x in self.xs])
        return fe

    def predict_next(self):
        return np.tanh(self.Ws[0] @ self.xs[1])
