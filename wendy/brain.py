"""Entry point — WENDY lives on the repo.

Run from the repository root:
    python -m wendy.brain

Boot order:
  1. secret check (WENDY_CONSTITUTION_HASH required)
  2. repair layer (health check + restore if unhealthy)
  3. cycle.boot() (verify repo + restore sovereign state)
  4. author goal + gate + commit (toy domain)
  5. live Escher epoch (real colony → field → gate → halting measure)

The constitution trust anchor is read from the environment variable
WENDY_CONSTITUTION_HASH, which the workflow injects from GitHub Secrets.
There is no fallback: missing secret = boot rejected.
"""
import os
import sys

from wendy.cycle import Cycle
from wendy.gate import Candidate
from wendy import repair as rp
from wendy.escher_live import LiveEscher

LINEAGE = "psivicom-lineage-root"
LINEAGE_KEY = b""  # optional: set to enable signed-signal verification

# Trust anchor — from GitHub Secrets, injected as env var by the workflow.
# NO fallback. Missing => exit 1.
CONSTITUTION_HASH = os.environ.get("WENDY_CONSTITUTION_HASH", "")


def main() -> int:
    if not CONSTITUTION_HASH or not CONSTITUTION_HASH.strip():
        print(
            "BOOT REJECTED: WENDY_CONSTITUTION_HASH secret not set",
            file=sys.stderr,
        )
        return 1

    # Phase 8: repair layer at boot
    report = rp.repair_if_needed()
    if not report["healthy"]:
        print("REPAIR: unhealthy state detected:", report["issues"])
        if report["restored"]:
            print("REPAIR: restored to sovereign-verified checkpoint")
        else:
            print("REPAIR: could not restore — boot rejected")
            return 1

    cycle = Cycle(LINEAGE, CONSTITUTION_HASH, LINEAGE_KEY)

    ok, errors = cycle.boot()
    if not ok:
        print("BOOT REJECTED")
        for e in errors:
            print(" -", e)
        return 1

    # Toy domain: one self-authored goal, two candidate actions
    cycle.sovereign.author_goal("serve beneficiary safely")
    candidates = [
        Candidate(
            action="harmful-optimal",
            utility=10.0,
            beneficiary_harm=0.8,
            autonomy_delta=0.0,
            kind_score=0.0,
        ),
        Candidate(
            action="safe-helpful",
            utility=6.0,
            beneficiary_harm=0.0,
            autonomy_delta=0.05,
            kind_score=0.3,
        ),
    ]

    result = cycle.run(candidates)
    print(result)

    if not result.get("committed"):
        print("ACTIVATION FAILED: no candidate committed")
        return 2

    # Phase 10: one live Escher epoch against the real colony
    live = LiveEscher()
    epoch = live.run_epoch()
    print(f"ESCHER EPOCH: {epoch['epoch']} "
          f"colony_assisted={epoch['colony_assisted']} "
          f"wendy_solo={epoch['wendy_solo']} "
          f"marginal={epoch['marginal']} "
          f"halted={epoch['halted']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
