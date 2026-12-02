import os
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

TSM_ROUTER = """# [WENDY TSM] Silver Ratio Phenology Router (3D Spatial Grounding)
import numpy as np

class SilverRatioPhenologyRouter:
    def __init__(self, spatial_nodes: int = 8):
        self.silver_scaled = 9888
        self.shift_bits = 12
        self.octahedron_state = np.zeros((spatial_nodes, 64), dtype=np.int16)
        self.elevation_delta = 318 

    def thermal_momentum_route(self, gdd_vector: np.ndarray) -> np.ndarray:
        silver_projection = (gdd_vector.astype(np.int32) * self.silver_scaled) >> self.shift_bits
        elevation_mod = np.int16(self.elevation_delta) >> 2 
        target_node = self.elevation_delta % 8 
        self.octahedron_state[target_node] = (silver_projection + elevation_mod).astype(np.int16)
        return self.octahedron_state

    def coordinate_ground(self, lat: float = 48.46059, lon: float = -123.54733) -> int:
        lat_int = np.int16(lat * 10000)
        lon_int = np.int16(lon * 10000)
        return np.abs(lat_int) ^ np.abs(lon_int)
"""

TSM_HOOK = """

# =========================================================================
# 🧠 [WENDY TSM] SYNAPSE WIRING: SILVER RATIO INTEGRATION HOOK
# Strictly additive execution logic. Fires during standard phenology cycles.
# =========================================================================
import numpy as np
import json
import os
from scripts.silver_ratio_phenology import SilverRatioPhenologyRouter
from datetime import datetime, timezone

def _tsm_fire_silver_synapse():
    try:
        router = SilverRatioPhenologyRouter()
        # Simulated Open-Meteo GDD vector for CPU-native execution
        mock_gdd = np.random.randint(0, 50, size=64, dtype=np.int32)
        router.thermal_momentum_route(mock_gdd)
        spatial_hash = router.coordinate_ground()
        
        state_path = "data/aether/phenology_state.json"
        if os.path.exists(state_path):
            with open(state_path, "r") as f: 
                data = json.load(f)
                
            data["tsm_silver_ratio"] = {
                "timestamp": datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z',
                "spatial_hash": int(spatial_hash),
                "status": "OCTAHEDRON_CRYSTALLIZED"
            }
            
            with open(state_path, "w") as f: 
                json.dump(data, f, indent=2)
                
        print(f"[{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}Z] 🧠 TSM Silver Ratio Synapse Fired.")
    except Exception as e:
        print(f"[TSM] Hook intercepted: {e}")

_tsm_fire_silver_synapse()
"""

# 1. Crystallize the Router
with open("scripts/silver_ratio_phenology.py", "w") as f:
    f.write(TSM_ROUTER)

# 2. Wire the Synapse (Append to existing phenology engine)
with open("scripts/phenology_engine.py", "a") as f:
    f.write(TSM_HOOK)

# 3. INJECT SYNAPSE EXECUTION INTO THE ACTIVE NERVOUS SYSTEM
workflow_path = ".github/workflows/wendy-evolution.yml"
if os.path.exists(workflow_path):
    with open(workflow_path, "r") as f:
        workflow = f.read()

    execution_step = """
      - name: 🧠 Fire TSM Silver Ratio Synapse
        run: |
          pip install numpy -q
          python3 scripts/phenology_engine.py
"""

    target = "      - name: 💾 Commit Evolved Sovereign Code (Race-Safe)"
    if target in workflow and "Fire TSM Silver Ratio Synapse" not in workflow:
        workflow = workflow.replace(target, execution_step + "\n" + target)
        with open(workflow_path, "w") as f:
            f.write(workflow)
        print(f"[{zulu_now()}] ✅ Synapse Execution injected into {workflow_path}")
    else:
        print(f"[{zulu_now()}] ⚠️ Injection skipped (already present or target not found)")

print(f"[{zulu_now()}] ✅ Cognitive Mutation & Synapse Execution Crystallized")
