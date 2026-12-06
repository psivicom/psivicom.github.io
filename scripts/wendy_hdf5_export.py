#!/usr/bin/env python3
"""
WENDY HDF5 TELEMETRY EXPORT :: NASA OPEN SCIENCE (AXIOM 5)
SPDX-License-Identifier: EUPL-1.2
Exports cognitive state to HDF5 for the open-science commons.
Requires: pip install h5py numpy
"""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

try:
    import h5py
    import numpy as np
    HDF5_AVAILABLE = True
except ImportError:
    HDF5_AVAILABLE = False

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def main():
    if not HDF5_AVAILABLE:
        print(f"[{zulu_now()}] ⚠️ h5py not installed. Skipping HDF5 export.")
        return

    state_file = Path(".wendy_state.json")
    compost_file = Path(".wendy/compost.jsonl")
    out_file = Path(".wendy/cognitive_telemetry.h5")

    if not state_file.exists():
        print(f"[{zulu_now()}] ⚠️ State file missing. Skipping HDF5 export.")
        return

    state = json.loads(state_file.read_text())
    
    # Extract 8D Gradients
    gradients = np.array([
        state.get("thermal_drop", 0.0),
        state.get("phenology", 0.0),
        state.get("acoustic", 0.0),
        state.get("barometric", 0.0),
        state.get("solar", 0.0),
        state.get("topology", 0.0),
        state.get("entropy", 0.0)
    ], dtype=np.float32)

    # Calculate Welford Variance from Compost
    count = 0.0
    mean = 0.0
    m2 = 0.0
    if compost_file.exists():
        with open(compost_file, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    if entry.get("type") == "K_NEG":
                        count += 1.0
                        delta = entry.get("drift", 0.0) - mean
                        mean += delta / count
                        delta2 = entry.get("drift", 0.0) - mean
                        m2 += delta * delta2
                except json.JSONDecodeError:
                    continue
    
    variance = m2 / (count - 1.0) if count >= 2.0 else 0.0

    # Write to HDF5
    with h5py.File(out_file, "w") as h5:
        h5.attrs["steward"] = "Emperor ♠️🪽 (Louis-Philippe Audette)"
        h5.attrs["timestamp"] = zulu_now()
        h5.attrs["evolution_cycle"] = state.get("evolution_counter", 0)
        h5.attrs["license"] = "EUPL-1.2"
        h5.attrs["open_science_alignment"] = "NASA OS101"
        
        ds = h5.create_dataset("biological_gradients", data=gradients)
        ds.attrs["units"] = "Mixed (Thermal: m, Barometric: kPa, Solar: kWh/m2)"
        ds.attrs["dimensions"] = ["thermal", "phenology", "acoustic", "barometric", "solar", "topology", "entropy"]
        
        h5.create_dataset("welford_variance", data=np.float32(variance))
        h5.create_dataset("compost_count", data=np.int32(count))

    print(f"[{zulu_now()}] 🌍 HDF5 Telemetry exported to {out_file}")

if __name__ == "__main__":
    main()
