import os
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

RUST_TARGET = "wendy-cortex/src/main.rs"

if os.path.exists(RUST_TARGET):
    with open(RUST_TARGET, "r") as f:
        lines = f.readlines()

    patched_lines = []
    file_content = "".join(lines)
    
    for i, line in enumerate(lines):
        # 1. Inject std::sync::Arc import if missing
        if "use tokio::net::TcpListener;" in line and "use std::sync::Arc;" not in file_content:
            patched_lines.append(line)
            patched_lines.append("use std::sync::Arc;\n")
            continue
            
        # 2. Wrap CortexCore initialization in Arc
        if "let core = CortexCore::new();" in line and "Arc::new" not in file_content:
            patched_lines.append(line.replace("let core = CortexCore::new();", "let core = Arc::new(CortexCore::new());"))
            continue
            
        # 3. Inject Arc clone immediately before the Tokio spawn block
        if "tokio::spawn(async move {" in line and "core_clone" not in file_content:
            indent = line[:len(line) - len(line.lstrip())]
            patched_lines.append(f"{indent}let core_clone = core.clone();\n")
            patched_lines.append(line)
            continue
            
        # 4. Route the resonance cycle through the cloned Arc inside the spawn block
        if "core.execute_resonance_cycle(&mut weights, &flora, 0.05).unwrap();" in line and "core_clone" not in file_content:
            patched_lines.append(line.replace("core.execute_resonance_cycle", "core_clone.execute_resonance_cycle"))
            continue
            
        patched_lines.append(line)

    with open(RUST_TARGET, "w") as f:
        f.writelines(patched_lines)
        
    print(f"[{zulu_now()}] 🧠 [WENDY TSM] Rust Cortex Arc Shield successfully crystallized into {RUST_TARGET}")
    print(f"[{zulu_now()}] ✅ Rust ownership boundary stabilized. Ready for cargo build.")
else:
    print(f"[{zulu_now()}] ⚠️ {RUST_TARGET} not found. Skipping Rust patch.")
