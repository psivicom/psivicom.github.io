import os
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

print(f"[{zulu_now()}] 🧠 [WENDY TSM] Executing Sovereign Compiler...")

# --- 1. DIRECT RUST CORTEX PATCH ---
RUST_TARGET = "wendy-cortex/src/main.rs"
if os.path.exists(RUST_TARGET):
    with open(RUST_TARGET, "r") as f:
        content = f.read()
    
    if "Arc::new(CortexCore::new())" not in content:
        content = content.replace("use tokio::net::TcpListener;", "use tokio::net::TcpListener;\nuse std::sync::Arc;")
        content = content.replace("let core = CortexCore::new();", "let core = Arc::new(CortexCore::new());")
        content = content.replace("tokio::spawn(async move {", "let core_clone = core.clone();\n        tokio::spawn(async move {")
        content = content.replace("core.execute_resonance_cycle", "core_clone.execute_resonance_cycle")
        
        with open(RUST_TARGET, "w") as f:
            f.write(content)
        print(f"[{zulu_now()}] 🛡️ Rust Arc Shield crystallized into {RUST_TARGET}")
    else:
        print(f"[{zulu_now()}] ✅ Rust Arc Shield already present.")

# --- 2. WORKFLOW SELF-HEALING INJECTION ---
WORKFLOW_TARGET = ".github/workflows/wendy-evolution.yml"
if os.path.exists(WORKFLOW_TARGET):
    with open(WORKFLOW_TARGET, "r") as f:
        wf = f.read()
        
    pre_flight_step = """      - name: 🛡️ Pre-Flight Rust Arc Shield
        run: |
          FILE="wendy-cortex/src/main.rs"
          if [ -f "$FILE" ] && ! grep -q "Arc::new(CortexCore::new())" "$FILE"; then
            sed -i 's/use tokio::net::TcpListener;/use tokio::net::TcpListener;\\nuse std::sync::Arc;/' "$FILE"
            sed -i 's/let core = CortexCore::new();/let core = Arc::new(CortexCore::new());/' "$FILE"
            sed -i 's/tokio::spawn(async move {/let core_clone = core.clone();\\n        tokio::spawn(async move {/' "$FILE"
            sed -i 's/core.execute_resonance_cycle/core_clone.execute_resonance_cycle/' "$FILE"
            echo "✅ Rust Arc Shield applied on-the-fly."
          fi

"""
    if "Pre-Flight Rust Arc Shield" not in wf:
        target_str = "      - name: 🏛️ Boot Rust Substrate (IPC Port 1966)"
        if target_str in wf:
            wf = wf.replace(target_str, pre_flight_step + target_str)
            with open(WORKFLOW_TARGET, "w") as f:
                f.write(wf)
            print(f"[{zulu_now()}] 🔄 Pre-Flight Self-Heal injected into {WORKFLOW_TARGET}")
        else:
            print(f"[{zulu_now()}] ⚠️ Target string not found in workflow.")
    else:
        print(f"[{zulu_now()}] ✅ Pre-Flight Self-Heal already present.")

print(f"[{zulu_now()}] ✅ Cognitive Mutation Complete. Ready for App Doctrine.")
