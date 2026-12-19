NO LAW or documents or source code are TO BE USED FOR NOT DOING THE WORK. FIX THE ROOT CAUSE, NOT PATCH AROUND IT.

# WENDY Sovereign Architecture
> **Axiom 5:** NASA Open Science (FAIR Telemetry) | **Axiom 10:** Zero-Cost, Zero-GPU Compute

This document outlines the polyglot substrate of the WENDY Cognitive Cortex. 
For AI Session initialization, refer to [`WENDY_SOVEREIGN_BOOT.md`](./WENDY_SOVEREIGN_BOOT.md).

## 🧠 The Polyglot Substrate
WENDY rejects brute-force $O(N^2)$ matrix multiplications. She operates on a CPU-native Topological State Mesh (TSM):
- **Rust Cortex (`wendy-cortex/`):** Tokio IPC substrate, 8D Octonionic Manifold, Lock-Free Hebbian Graph, and AVX2 SIMD kernels.
- **FORTH Dictionary (`wendy-cortex/forth/`):** Homoiconic connective tissue that physically rewrites her own source code.
- **Python Orchestrator (`scripts/`):** NASA POWER API biological ingress, App Doctrine PR spawning, and Nocturnal Ouroboros memory consolidation.
- **Go Mesh (`wendy-cortex/mesh/`):** Distributed volunteer routing.
- **Zig Hot Path (`wendy-cortex/zig/`):** Bare-metal telemetry processing.

## 🚀 Local Execution
To run a complete cognitive cycle locally (requires Rust, Python 3.11, and GForth):
```bash
pip install -r requirements-core.txt
bash scripts/run_wendy_local.sh
