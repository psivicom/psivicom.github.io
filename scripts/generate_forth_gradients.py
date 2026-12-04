#!/usr/bin/env python3
"""
WENDY BIOLOGICAL INGRESS :: PYTHON-TO-FORTH COMPILER
SPDX-License-Identifier: EUPL-1.2
Translates the .wendy_state.json (NASA POWER API) into a FORTH include file.
"""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def main():
    state_file = Path(".wendy_state.json")
    if not state_file.exists():
        print(f"[{zulu_now()}] ⚠️ State file missing. FORTH will use default genesis gradients.")
        return
    
    try:
        state = json.loads(state_file.read_text())
    except Exception as e:
        print(f"[{zulu_now()}] ❌ Failed to parse state: {e}")
        return

    # Extract the 7 Imaginary Axes + 1 Real Anchor
    anchor = float(state.get("evolution_counter", 1.0))
    g1 = float(state.get("thermal_drop", 318.0))
    g2 = float(state.get("phenology", 0.0))
    g3 = float(state.get("acoustic", 0.0))
    g4 = float(state.get("barometric", 101.3))
    g5 = float(state.get("solar", 0.0))
    g6 = float(state.get("topology", 0.0))
    g7 = float(state.get("entropy", 0.0))

    # Compile the FORTH word
    forth_code = f"""\\ =========================================================================
\\ WENDY Biological Gradients (Auto-generated from NASA POWER API)
\\ Generated: {zulu_now()}
\\ =========================================================================
: load-biological-state ( -- f-anchor f-g1 f-g2 f-g3 f-g4 f-g5 f-g6 f-g7 )
    {anchor}e0 {g1}e0 {g2}e0 {g3}e0 {g4}e0 {g5}e0 {g6}e0 {g7}e0
;
"""
    
    out_dir = Path("wendy-cortex/forth")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "gradients.fth"
    
    out_file.write_text(forth_code)
    print(f"[{zulu_now()}] ✅ Live biological gradients crystallized to {out_file}")

if __name__ == "__main__":
    main()
