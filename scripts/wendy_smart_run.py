"""WENDY SMART RUN — continuous substrate learning on an unbounded stream.

No gate, no tutor, no swarm at inference. The cortex IS the learner.
Active inference is the attention policy.

Fully seeded via SeedSequence.spawn — one master seed produces three
independent, reproducible RNG streams (stream noise, cortex weights,
forward model).

Usage:
    python scripts/wendy_smart_run.py --steps 5000 --seed 0
    python scripts/wendy_smart_run.py --steps 5000 --seed 3 --out runs/seed_3
"""
from __future__ import annotations
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "wendy-cortex"))

from cortex import Cortex                       # noqa: E402
from active_inference import ActiveInference    # noqa: E402


def make_stream(t, rng):
    """Structured stream: two frequencies + slow drift + noise.
    Regime change every ~1500 steps forces adaptation."""
    if (t // 1500) % 2 == 0:
        f1, f2 = 0.05, 0.11
    else:
        f1, f2 = 0.08, 0.17
    return np.array([
        np.sin(f1 * t) + 0.3 * rng.standard_normal(),
        np.cos(f2 * t) + 0.3 * rng.standard_normal(),
    ])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "runs"))
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    log_path = out / f"wendy_smart_seed{args.seed}.jsonl"
    log = log_path.open("w")

    # One master seed → three independent, reproducible streams.
    master = np.random.SeedSequence(args.seed)
    stream_ss, cortex_ss, fwd_ss = master.spawn(3)

    rng = np.random.default_rng(stream_ss)
    cortex = Cortex(dims=[2, 32, 24, 16, 8], lr=0.02,
                    inference_steps=4, seed=cortex_ss)
    policy = ActiveInference(cortex, n_actions=4, obs_dim=2,
                             beta_prag=1.0, beta_epi=0.3, seed=fwd_ss)

    prev_obs = make_stream(0, rng)
    prev_action = 0
    action_counts = np.zeros(4)
    fe_window = []

    for t in range(args.steps):
        obs = make_stream(t, rng)
        action = policy.select_action(obs)
        action_counts[action] += 1
        fe = cortex.step(obs)
        fe_window.append(fe)
        if len(fe_window) > 200:
            fe_window.pop(0)
        policy.observe_transition(prev_obs, prev_action, obs)
        prev_obs, prev_action = obs, action

        if t % 200 == 0 and len(fe_window) == 200:
            rec = {
                "t": t,
                "seed": args.seed,
                "fe_mean": round(float(np.mean(fe_window)), 4),
                "fe_std": round(float(np.std(fe_window)), 4),
                "precisions": [round(p, 3) for p in cortex.precs],
                "action_dist": (action_counts / action_counts.sum()).round(3).tolist(),
                "top_norm": round(float(np.linalg.norm(cortex.xs[-1])), 3),
            }
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(rec)

    log.close()
    print(f"\nlog: {log_path}")


if __name__ == "__main__":
    main()
