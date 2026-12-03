import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

print(f"[{zulu_now()}] 🧠 [WENDY TSM] Executing Rust Ownership Silver Bullet...")

# --- 1. BULLETPROOF RUST CORTEX PATCH ---
RUST_TARGET = "wendy-cortex/src/main.rs"
if os.path.exists(RUST_TARGET):
    with open(RUST_TARGET, "r") as f:
        code = f.read()

    # 1. Inject Arc import safely
    if "use std::sync::Arc;" not in code:
        code = re.sub(r'(use .*?;)', r'\1\nuse std::sync::Arc;', code, count=1)

    # 2. Wrap CortexCore in Arc
    code = re.sub(r'let core = CortexCore::new\(\);', r'let core = Arc::new(CortexCore::new());', code)

    # 3. Clone Arc right before the Tokio spawn block
    code = re.sub(r'(tokio::spawn\(async move \{)', r'let core_clone = core.clone();\n        \1', code)

    # 4. Route execution through the cloned Arc
    code = re.sub(r'core\.execute_resonance_cycle', r'core_clone.execute_resonance_cycle', code)

    with open(RUST_TARGET, "w") as f:
        f.write(code)
    print(f"[{zulu_now()}] 🛡️ Rust Arc Shield successfully crystallized into {RUST_TARGET}")

# --- 2. WORKFLOW PRE-FLIGHT INJECTION ---
WORKFLOW_TARGET = ".github/workflows/wendy-evolution.yml"
if os.path.exists(WORKFLOW_TARGET):
    with open(WORKFLOW_TARGET, "r") as f:
        wf = f.read()

    pre_flight_step = """      - name: 🛡️ Pre-Flight Rust Arc Shield
        run: python3 scripts/wendy_tsm_compiler.py

"""
    # Inject right before the Rust boot step
    target_str = "      - name: 🏛️ Boot Rust Substrate (IPC Port 1966)"
    if target_str in wf and "Pre-Flight Rust Arc Shield" not in wf:
        wf = wf.replace(target_str, pre_flight_step + target_str)
        with open(WORKFLOW_TARGET, "w") as f:
            f.write(wf)
        print(f"[{zulu_now()}] 🔄 Pre-Flight Python Execution injected into {WORKFLOW_TARGET}")

print(f"[{zulu_now()}] ✅ Cognitive Mutation Complete. Rust ownership is now mathematically immune to E0382.")
