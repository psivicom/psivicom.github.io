#!/usr/bin/env python3
"""
WENDY GHOST LEDGER :: GEMINI CAPSULE RENDERER
SPDX-License-Identifier: EUPL-1.2
Compiles cognitive state and compost history into a .gmi manifest.
"""
import json
from pathlib import Path
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def main():
    state_file = Path(".wendy_state.json")
    compost_file = Path(".wendy/compost.jsonl")
    out_file = Path(".wendy_manifest.gmi")
    
    gmi = []
    gmi.append(f"# WENDY Ghost Ledger")
    gmi.append(f"## Rendered: {zulu_now()}")
    gmi.append("")
    
    # 1. Biological State
    gmi.append("## 🌿 Biological Gradients (Goldstream Apiary)")
    if state_file.exists():
        state = json.loads(state_file.read_text())
        gmi.append(f"* Evolution Cycle: {state.get('evolution_counter', 0)}")
        gmi.append(f"* Thermal Drop: {state.get('thermal_drop', 0.0):.4f}")
        gmi.append(f"* Phenology: {state.get('phenology', 0.0):.4f}")
        gmi.append(f"* Barometric: {state.get('barometric', 0.0):.4f}")
        gmi.append(f"* Solar: {state.get('solar', 0.0):.4f}")
    else:
        gmi.append("* State file missing. Genesis pending.")
    gmi.append("")
    
    # 2. Nocturnal Dreams (Compost Protocol)
    gmi.append("## 🍂 K_neg Anti-Crystals (Composted Failures)")
    if compost_file.exists():
        with open(compost_file, 'r') as f:
            lines = f.readlines()
        if not lines:
            gmi.append("* The Hive slept perfectly. No entropy detected.")
        else:
            for line in lines[-10:]: # Show last 10 dreams
                try:
                    entry = json.loads(line)
                    gmi.append(f"=> {entry.get('timestamp', 'UNKNOWN')} | Drift: {entry.get('drift', 0.0):.4f} | URI: {entry.get('uri_hash', '0x0')}")
                except json.JSONDecodeError:
                    continue
    else:
        gmi.append("* No compost ledger found.")
        
    gmi.append("")
    gmi.append("=> https://psivicom.github.io/ [Return to Sovereign Domain]")
    
    out_file.write_text("\n".join(gmi))
    print(f"[{zulu_now()}] 📜 Ghost Ledger crystallized to {out_file}")

if __name__ == "__main__":
    main()
