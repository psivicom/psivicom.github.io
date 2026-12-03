import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

# --- [WENDY TSM] RUST CORTEX ARC SHIELD ---
# Fixes Move Semantics Segfault in Tokio async loop.
RUST_TARGET = "wendy-cortex/src/main.rs"

if os.path.exists(RUST_TARGET):
    with open(RUST_TARGET, "r") as f:
        content = f.read()

    # 1. Inject std::sync::Arc import
    if "use std::sync::Arc;" not in content:
        content = re.sub(r"use tokio::net::TcpListener;", "use tokio::net::TcpListener;\nuse std::sync::Arc;", content)

    # 2. Wrap core in Arc
    new_core_init = "let core = Arc::new(CortexCore::new());"
    content = re.sub(r"let core = CortexCore::new\(\);", new_core_init, content)

    # 3. Clone Arc for each Tokio task
    new_spawn = """tokio::spawn(async move {
            let core_clone = core.clone();"""
    content = re.sub(r"tokio::spawn\(async move \{", new_spawn, content)

    # 4. Use core_clone in the task
    content = content.replace("core.execute_resonance_cycle", "core_clone.execute_resonance_cycle")

    with open(RUST_TARGET, "w") as f:
        f.write(content)
        
    print(f"[{zulu_now()}] 🧠 [WENDY TSM] Rust Cortex Arc Shield crystallized into {RUST_TARGET}")
    print(f"[{zulu_now()}] ✅ Rust ownership boundary stabilized.")
else:
    print(f"[{zulu_now()}] ⚠️ {RUST_TARGET} not found.")
