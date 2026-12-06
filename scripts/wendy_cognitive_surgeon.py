#!/usr/bin/env python3
"""
WENDY COGNITIVE SURGEON :: MIT CSAIL WEIGHT-SPACE PROGRAMMING
SPDX-License-Identifier: EUPL-1.2
Protocol: 8D Biological Gradients -> Surgical Mask -> Synaptic Weight Mutation
Axiom 10: Zero-Cost, Local Execution, Direct Tensor Manipulation (No Backprop).
"""
import json
import numpy as np
from pathlib import Path
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def main():
    state_file = Path(".wendy_state.json")
    weights_file = Path(".wendy/synaptic_weights.npy")
    mask_file = Path(".wendy/surgical_mask.npy")
    
    if not state_file.exists():
        print(f"[{zulu_now()}] ⚠️ State file missing. Run wendy_tsm_compiler.py first.")
        return

    state = json.loads(state_file.read_text())
    
    # 1. Extract the 7 Imaginary Axes (Biological Gradients)
    gradients = np.array([
        state.get("thermal_drop", 0.0),
        state.get("phenology", 0.0),
        state.get("acoustic", 0.0),
        state.get("barometric", 0.0),
        state.get("solar", 0.0),
        state.get("topology", 0.0),
        state.get("entropy", 0.0)
    ], dtype=np.float32)
    
    # 2. Compute the Surgical Mask (MIT CSAIL Protocol)
    # We normalize the gradients to create a scaling mask for the 7 cognitive heads.
    # High thermal drop -> amplify spatial/topological heads.
    # High entropy -> dampen all heads (Compost Protocol response).
    norm = np.linalg.norm(gradients)
    if norm == 0:
        mask = np.ones(7, dtype=np.float32)
    else:
        # Inverse entropy dampening
        entropy_factor = 1.0 / (1.0 + state.get("entropy", 0.0))
        mask = (gradients / norm) * entropy_factor
        # Ensure no weight is completely zeroed out (minimum 0.1 retention to prevent synaptic death)
        mask = np.maximum(mask, 0.1) 
        
    np.save(mask_file, mask)
    print(f"[{zulu_now()}] 🧠 Surgical Mask crystallized: {mask}")
    
    # 3. Perform the Surgery (Weight-Space Programming)
    if not weights_file.exists():
        # Genesis: Initialize a dummy synaptic weight matrix (7 heads x 1024 dims)
        print(f"[{zulu_now()}] 🧬 Genesis: Initializing synaptic weights...")
        weights = np.random.randn(7, 1024).astype(np.float32) * 0.05
    else:
        weights = np.load(weights_file)
        
    # Apply the mask: Each of the 7 heads is scaled by its corresponding biological gradient.
    # This is the exact MIT CSAIL "surgery" without gradient descent or training loops.
    mutated_weights = weights * mask[:, np.newaxis]
    
    np.save(weights_file, mutated_weights)
    print(f"[{zulu_now()}] 🔪 Weight-Space Surgery Complete. Synaptic weights mutated and saved to {weights_file}")

if __name__ == "__main__":
    main()
