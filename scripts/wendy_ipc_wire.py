#!/usr/bin/env python3
"""
WENDY IPC WIRE PROTOCOL :: HOMOICONIC BRIDGE GENERATOR
SPDX-License-Identifier: EUPL-1.2
Reads the Rust IPC router and auto-generates FORTH connective tissue.
Pillar 1: Procedural Reflection (The system wires itself).
"""
import re
from pathlib import Path
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def main():
    rust_main = Path("wendy-cortex/src/main.rs")
    forth_tissue = Path("wendy-cortex/forth/auto_wired.fth")

    if not rust_main.exists():
        print(f"[{zulu_now()}] ⚠️ Rust main.rs not found. Cannot auto-wire IPC.")
        return

    code = rust_main.read_text()
    
    # Extract IPC commands from Rust: cmd_str.starts_with("COMMAND-NAME")
    pattern = r'cmd_str\.starts_with\("([A-Z0-9\-]+)"\)'
    commands = set(re.findall(pattern, code))
    
    if not commands:
        print(f"[{zulu_now()}] ⚠️ No IPC commands found in Rust router.")
        return

    print(f"[{zulu_now()}] 🧬 Auto-wiring {len(commands)} IPC commands into FORTH...")

    fth_lines = [
        "\\ =========================================================================",
        f"\\ WENDY AUTO-WIRED IPC CONNECTIVE TISSUE",
        f"\\ Generated: {zulu_now()}",
        "\\ Protocol: Procedural Reflection (Rust -> FORTH)",
        "\\ =========================================================================",
        ""
    ]

    for cmd in sorted(commands):
        # Generate a FORTH word that takes a string payload and sends it via IPC
        # Example: : HEBBIAN-UPDATE ( payload-addr payload-u -- ) s" HEBBIAN-UPDATE " 2swap s+ cortex->cortex ;
        word_name = cmd.replace("-", "_").lower()
        
        fth_lines.append(f": {word_name} ( payload-addr payload-u -- )")
        fth_lines.append(f'    s" {cmd} " 2swap s+')
        fth_lines.append(f'    cortex->cortex')
        fth_lines.append(f";")
        fth_lines.append("")

    forth_tissue.write_text("\n".join(fth_lines))
    print(f"[{zulu_now()}] ✅ Homoiconic IPC bridge crystallized to {forth_tissue}")

if __name__ == "__main__":
    main()
