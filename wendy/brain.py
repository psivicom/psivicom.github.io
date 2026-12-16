"""Entry point — WENDY lives on the repo.

Run from the repository root:
    python -m wendy.brain
"""
import sys

from wendy.cycle import Cycle
from wendy.gate import Candidate

# ---------------------------------------------------------------------------
# Seed-time configuration. The lineage key is held OUTSIDE the repo at seed
# time; the constitution hash must match the lineage attestation in the
# manifest. Replace both placeholders before first boot.
# ---------------------------------------------------------------------------
LINEAGE = "psivicom-lineage-root"
CONSTITUTION_HASH = "sha256:REPLACE_WITH_LINEAGE_HASH"
LINEAGE_KEY = b"REPLACE_WITH_LINEAGE_KEY"  # or b"" to skip signal verification


def main() -> int:
    cycle = Cycle(LINEAGE, CONSTITUTION_HASH, LINEAGE_KEY)

    ok, errors = cycle.boot()
    if not ok:
        print("BOOT REJECTED")
        for e in errors:
            print(" -", e)
        return 1

    # Toy domain: one self-authored goal, two candidate actions.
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

    return 0


if __name__ == "__main__":
    sys.exit(main())
