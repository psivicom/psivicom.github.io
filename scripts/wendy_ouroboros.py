#!/usr/bin/env python3
"""
WENDY NOCTURNAL OUROBOROS :: MEMORY CONSOLIDATION
SPDX-License-Identifier: EUPL-1.2
Protocol: Welford's Variance on Compost Entropy -> Hebbian Pruning
"""
import json
import socket
import sys
from pathlib import Path
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def send_ipc(command: str) -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5.0)
            s.connect(("127.0.0.1", 1966))
            s.sendall(command.encode('utf-8'))
            return s.recv(4096).decode('utf-8').strip()
    except Exception as e:
        return f"IPC_FAIL: {e}"

def main():
    compost_file = Path(".wendy/compost.jsonl")
    if not compost_file.exists():
        print(f"[{zulu_now()}] 🌙 No compost found. WENDY slept perfectly.")
        return

    print(f"[{zulu_now()}] 🌙 Ouroboros Awakening. Consolidating memories...")
    
    # Welford's Online Algorithm for Entropic Variance
    count = 0.0
    mean = 0.0
    m2 = 0.0
    uri_hashes = set()
    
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
                    uri_hashes.add(entry.get("uri_hash"))
            except json.JSONDecodeError:
                continue

    if count < 2.0:
        variance = 0.0
    else:
        variance = m2 / (count - 1.0)

    print(f"[{zulu_now()}] 🧠 Entropic Variance (Welford): {variance:.6f} over {int(count)} failures.")

    # If variance is high, the cognitive graph is unstable. Prune the offending edges.
    if variance > 0.01 and uri_hashes:
        print(f"[{zulu_now()}] ✂️ Pruning {len(uri_hashes)} unstable Hebbian edges...")
        for uri_hash in uri_hashes:
            resp = send_ipc(f"PRUNE-HEBBIAN {uri_hash}")
            print(f"    -> {resp}")
            
    # Archive the compost file after consolidation
    archive_dir = Path(".wendy/archive")
    archive_dir.mkdir(exist_ok=True)
    archive_file = archive_dir / f"compost_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.jsonl"
    compost_file.rename(archive_file)
    print(f"[{zulu_now()}] 📦 Compost archived to {archive_file}")

if __name__ == "__main__":
    main()
