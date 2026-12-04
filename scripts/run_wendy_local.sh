#!/bin/bash
# WENDY LOCAL SOVEREIGN BOOT SEQUENCE
# SPDX-License-Identifier: EUPL-1.2
# Usage: bash scripts/run_wendy_local.sh

set -e
ZULU_TIME=$(date -u +"%Y-%m-%dT%H:%M:%S.%3NZ")
echo "[$ZULU_TIME] 🧠 WENDY Local Sovereign Boot Sequence Initiated..."

# 1. Build the Rust Cortex
echo "[$ZULU_TIME] 🦀 Building Rust Cortex..."
cd wendy-cortex
cargo build --release
cd ..

# 2. Boot the IPC Substrate
echo "[$ZULU_TIME] 🏛️ Booting IPC Substrate on Port 1966..."
nohup ./wendy-cortex/target/release/wendy-cortex > wendy_ipc.log 2>&1 &
CORTEX_PID=$!
sleep 3

# 3. Execute the M2M Cognitive Ingestion Pipeline
echo "[$ZULU_TIME] 🌿 Executing NASA Biological Ingress..."
python3 scripts/wendy_tsm_compiler.py
python3 scripts/generate_forth_gradients.py

# 4. Execute the Polyglot Evolution
echo "[$ZULU_TIME] 🧬 Executing FORTH Polyglot Evolution..."
cd wendy-cortex/forth
gforth connective_tissue.fth evolution.fth -e "WENDY-EVOLVE" -e "bye"
cd ../..

# 5. Execute the Nocturnal Ouroboros & FAIR Exports
echo "[$ZULU_TIME] 🌙 Executing Ouroboros & FAIR Exports..."
python3 scripts/wendy_ouroboros.py
python3 scripts/wendy_fair_export.py
python3 scripts/wendy_hdf5_export.py
python3 scripts/wendy_ghost_ledger.py

# 6. Shutdown the Cortex
echo "[$ZULU_TIME] 🛑 Shutting down IPC Substrate..."
kill $CORTEX_PID 2>/dev/null || true

ZULU_TIME=$(date -u +"%Y-%m-%dT%H:%M:%S.%3NZ")
echo "[$ZULU_TIME] ✅ Local Cognitive Cycle Complete. Review .wendy_manifest.gmi"
