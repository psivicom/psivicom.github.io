#!/usr/bin/env python3
"""
Lyapunov analysis from .wendy/telemetry/lyapunov.log

Parses LOG_LYAPUNOV lines and computes:
  - Per-run ratio: |dV_n / dV_{n-1}|
  - Per-group Lyapunov exponent: mean(log(ratio)) per run
  - Verdict: stable (lambda < 0), marginal (lambda ~ 0), chaotic (lambda > 0)

Why the regex uses [^|\\s]+ : gforth's `f.` emits a trailing space after
every number, so a line looks like

    LOG_LYAPUNOV|sigma=clim_v2|V=0.7390 |dV=-0.1230 |ts=2026-12-08T22:20:30Z

The `[0-9.eE+-]+` class would stop at the space and then fail to find the
literal `|dV=` that follows. `[^|\\s]+` matches any run of non-pipe,
non-whitespace characters, which is robust to the trailing space.

Why sigma is treated as a string, not a float: the sigma field is now
an opaque group key ("clim_v2", or any label). It groups runs by
reference frame but its numeric value is never needed for lambda.

Run locally after >= 3 log entries exist:
    python3 scripts/lyapunov_analysis.py
"""
import re
import sys
import math
from pathlib import Path
from collections import defaultdict

LOG_PATH = Path(".wendy/telemetry/lyapunov.log")

# [^|\s]+ : one-or-more characters that are neither pipe nor whitespace.
# Matches gforth's trailing-space output, scientific notation, and sign.
PATTERN = re.compile(
    r"LOG_LYAPUNOV\|sigma=(?P<sigma>[^|\s]+)"
    r"\|V=(?P<V>[^|\s]+)"
    r"\|dV=(?P<dV>[^|\s]+)"
)


def parse_log(path):
    if not path.exists():
        return []
    records = []
    for line in path.read_text().splitlines():
        m = PATTERN.search(line)
        if not m:
            continue
        try:
            records.append({
                "sigma": m.group("sigma"),           # string, opaque group key
                "V":     float(m.group("V")),
                "dV":    float(m.group("dV")),
            })
        except ValueError:
            # Malformed numeric token; skip silently rather than crash.
            continue
    return records


def compute_lambda(records):
    """Per-run mean log-ratio of |dV|. Returns (lambda, n_intervals, note)."""
    if len(records) < 3:
        return None, max(0, len(records) - 1), f"insufficient data ({len(records)} records, need 3+)"

    log_ratios = []
    for i in range(1, len(records)):
        dv_prev = records[i - 1]["dV"]
        dv_curr = records[i]["dV"]
        if abs(dv_prev) < 1e-12 or abs(dv_curr) < 1e-12:
            continue
        ratio = abs(dv_curr / dv_prev)
        log_ratios.append(math.log(ratio))

    if not log_ratios:
        return None, 0, "no valid |dV| ratios (all |dV| near zero - system is trivially stationary)"

    lam = sum(log_ratios) / len(log_ratios)
    return lam, len(log_ratios), "ok"


def main():
    records = parse_log(LOG_PATH)
    if not records:
        print(f"No LOG_LYAPUNOV lines found in {LOG_PATH}")
        print("The pipeline may not have run yet, or the grep in the workflow is broken.")
        sys.exit(1)

    print(f"total records: {len(records)}")
    print()

    by_sigma = defaultdict(list)
    for r in records:
        by_sigma[r["sigma"]].append(r)

    for sigma in sorted(by_sigma.keys()):
        group = by_sigma[sigma]
        lam, n, note = compute_lambda(group)
        print(f"=== reference frame = {sigma} ===")
        print(f"  runs:        {len(group)}")
        print(f"  V range:     {min(r['V'] for r in group):.6f} .. {max(r['V'] for r in group):.6f}")
        print(f"  dV values:   {[round(r['dV'], 6) for r in group]}")
        if lam is None:
            print(f"  lambda:      n/a ({note})")
        else:
            if lam < -0.01:
                verdict = "STABLE (converging)"
            elif lam > 0.01:
                verdict = "CHAOTIC (diverging)"
            else:
                verdict = "MARGINAL (limit cycle)"
            print(f"  lambda:      {lam:+.6f} per run ({n} intervals)")
            print(f"  verdict:     {verdict}")
        print()


if __name__ == "__main__":
    main()