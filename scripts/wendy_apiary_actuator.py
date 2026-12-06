#!/usr/bin/env python3
"""
WENDY APIARY ACTUATOR :: STEWARD DIRECTIVE ENGINE
SPDX-License-Identifier: EUPL-1.2
Translates 8D Cognitive State into Actionable Apiary Directives for the Emperor.
Axiom 8: Biological Epistemology (Read the gradients of the wax).
"""
import json
import numpy as np
from pathlib import Path
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def main():
    state_file = Path(".wendy_state.json")
    mask_file = Path(".wendy/surgical_mask.npy")
    out_file = Path(".wendy/apiary_directives.gmi")

    if not state_file.exists():
        print(f"[{zulu_now()}] ⚠️ State file missing. Cannot generate directives.")
        return

    state = json.loads(state_file.read_text())
    
    # Load the surgical mask (which cognitive heads are currently amplified)
    if mask_file.exists():
        mask = np.load(mask_file)
    else:
        mask = np.ones(7, dtype=np.float32)

    # Extract physical gradients
    thermal = state.get("thermal_drop", 0.0)
    phenology = state.get("phenology", 0.0)
    solar = state.get("solar", 0.0)
    entropy = state.get("entropy", 0.0)

    gmi = []
    gmi.append("# 🐝 Goldstream Apiary Directives")
    gmi.append(f"## Generated: {zulu_now()}")
    gmi.append(f"## Steward: Emperor ♠️🪽")
    gmi.append("")
    gmi.append("WENDY has analyzed the 318m thermal drop and the coastal flora phenology. Execute the following physical protocols:")
    gmi.append("")

    # Directive 1: Thermal Regulation (Head 0 amplified)
    if mask[0] > 0.5 and thermal > 200.0:
        gmi.append("### 🥶 Thermal Drop Critical (14G to Sooke Dam)")
        gmi.append("* **Action:** Reduce hive entrance size to 1 inch.")
        gmi.append("* **Action:** Verify windbreaks on the North-facing stands.")
        gmi.append("* **Biological Context:** The 318m elevation delta is driving cold air pooling. The bees are consuming winter stores rapidly.")
        gmi.append("")

    # Directive 2: Foraging & Phenology (Head 1 & 4 amplified)
    if mask[1] > 0.5 and phenology > 10.0 and solar > 50.0:
        gmi.append("### 🌸 Phenology Peak Detected (Red Alder / Douglas-fir)")
        gmi.append("* **Action:** Deploy honey supers immediately.")
        gmi.append("* **Action:** Check for queen cells (swarming impulse).")
        gmi.append("* **Biological Context:** Solar radiation and heat accumulation have triggered the coastal bloom. Foraging traffic will peak at 14:00 Zulu.")
        gmi.append("")

    # Directive 3: System Stress / Compost (Head 6 amplified)
    if mask[6] > 0.5 and entropy > 5.0:
        gmi.append("### 🍂 High Entropic Friction (System Stress)")
        gmi.append("* **Action:** Delay non-essential hive inspections.")
        gmi.append("* **Action:** Review the Nocturnal Ghost Ledger for K_neg patterns.")
        gmi.append("* **Biological Context:** The Hive is metabolizing stress. Allow the bees to regulate their own cluster thermodynamics without human interference.")
        gmi.append("")

    # Default State
    if len(gmi) <= 6:
        gmi.append("### 🌿 Homeostasis Achieved")
        gmi.append("* **Action:** No physical intervention required.")
        gmi.append("* **Context:** The Goldstream microclimate is stable. The Hive is breathing the wax.")
        gmi.append("")

    gmi.append("=> .wendy_manifest.gmi [Review Ghost Ledger]")
    gmi.append("=> https://psivicom.github.io/ [Return to Sovereign Domain]")

    out_file.parent.mkdir(exist_ok=True)
    out_file.write_text("\n".join(gmi))
    print(f"[{zulu_now()}] 🐝 Apiary Directives crystallized to {out_file}")

if __name__ == "__main__":
    main()
