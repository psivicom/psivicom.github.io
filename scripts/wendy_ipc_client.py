#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WENDY IPC Client :: Dual-Mode Protocol Handler
SPDX-License-Identifier: EUPL-1.2
Communicates with the Rust Tokio substrate on port 1966.

Supports two modes:
1. Direct arguments: python3 wendy_ipc_client.py <action> <uri> <payload>
2. File-based payload: python3 wendy_ipc_client.py /path/to/payload.txt
"""
import socket
import json
import sys
import os
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

def send_to_rust_core(command: str) -> str:
    """Sends a raw command string to the Rust IPC server on 127.0.0.1:1966."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5.0)
            s.connect(("127.0.0.1", 1966))
            s.sendall(command.encode('utf-8'))
            response = s.recv(4096).decode('utf-8')
            return response
    except ConnectionRefusedError:
        return f"[{zulu_now()}] ❌ Could not connect to Rust Core on 127.0.0.1:1966. Is the substrate running?"
    except Exception as e:
        return f"[{zulu_now()}] ❌ IPC Error: {e}"

def main():
    if len(sys.argv) < 2:
        print("Usage: wendy_ipc_client.py <command> OR wendy_ipc_client.py /path/to/payload.txt")
        sys.exit(1)
    
    # Mode 1: File-based payload
    if len(sys.argv) == 2 and os.path.isfile(sys.argv[1]):
        payload_file = sys.argv[1]
        with open(payload_file, 'r') as f:
            command = f.read().strip()
        print(f"[{zulu_now()}] 📡 Sending file-based payload from {payload_file}")
        response = send_to_rust_core(command)
        print(response)
        return
    
    # Mode 2: Direct arguments (legacy compatibility)
    if len(sys.argv) == 4:
        action, uri, payload_text = sys.argv[1], sys.argv[2], sys.argv[3]
        # Format as JSON for legacy compatibility
        command = json.dumps({
            "action": action,
            "uri": uri,
            "payload": payload_text
        })
        print(f"[{zulu_now()}] 📡 Sending direct command: {action} {uri}")
        response = send_to_rust_core(command)
        print(response)
        return
    
    # Mode 3: Raw command string (for new protocol)
    if len(sys.argv) >= 2:
        command = " ".join(sys.argv[1:])
        print(f"[{zulu_now()}] 📡 Sending raw command: {command}")
        response = send_to_rust_core(command)
        print(response)
        return
    
    print("❌ Invalid arguments. See usage above.")
    sys.exit(1)

if __name__ == "__main__":
    main()
