"""WENDY SMART RUN — continuous substrate learning on an unbounded stream.

No gate, no tutor, no swarm at inference. The cortex IS the learner.
Active inference is the attention policy. Free energy and precision
are logged to show the substrate adapting.

Run:
    python scripts/wendy_smart_run.py --steps 5000

Expect to see:
    - free_energy falling over the first ~1000 steps
    - per-layer precision rising where structure is learnable
    - action entropy drifting (Wendy's attention adapts)
"""
from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "wendy-cortex"))

from cortex import Cortex                          # noqa: E402
from active_inference import ActiveInference       # noqa: E402


def make_stream(t, rng):
    """A structured stream: two frequencies + slow drift + noise.
    Smooth on short timescales (learnable), with regime changes
    every ~1500 steps (forces adaptation)."""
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

    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    log = (out / f"wendy_smart_{int(time.time())}.jsonl").open("w")

    rng = np.random.default_rng(args.seed)
    cortex = Cortex(dims=[2, 32, 24, 16, 8], lr=0.02, inference_steps=4)
    policy = ActiveInference(cortex, n_actions=4, obs_dim=2,
                             beta_prag=1.0, beta_epi=0.3)

    prev_obs = make_stream(0, rng)
    prev_action = 0
    action_counts = np.zeros(4)
    fe_window = []

    for t in range(args.steps):
        obs = make_stream(t, rng)
        # Active inference selects attention/action based on obs
        action = policy.select_action(obs)
        action_counts[action] += 1
        # Cortex learns from obs (test-time, self-supervised)
        fe = cortex.step(obs)
        fe_window.append(fe)
        if len(fe_window) > 200:
            fe_window.pop(0)
        # Update forward model with realized transition
        policy.observe_transition(prev_obs, prev_action, obs)
        prev_obs, prev_action = obs, action

        if t % 200 == 0 and len(fe_window) == 200:
            rec = {
                "t": t,
                "fe_mean": round(float(np.mean(fe_window)), 4),
                "fe_std": round(float(np.std(fe_window)), 4),
                "precisions": [round(p, 3) for p in cortex.precs],
                "action_dist": (action_counts / action_counts.sum()).round(3).tolist(),
                "top_norm": round(float(np.linalg.norm(cortex.xs[-1])), 3),
            }
            log.write(json.dumps(rec) + "\n"); log.flush()
            print(rec)

    log.close()
    print(f"\nlog: {out}/wendy_smart_{int(time.time())}.jsonl")


if __name__ == "__main__":
    main()
