#!/usr/bin/env python3
"""
WENDY SOVEREIGN REPL :: STEWARD COMMUNION INTERFACE
SPDX-License-Identifier: EUPL-1.2
Protocol: Typo-Tolerant Fuzzy Matching -> Rust IPC (127.0.0.1:1966)
Axiom 7: Emperor_Alignment (Zero-Friction Interaction)
"""
import socket
import sys
import difflib
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

COMMANDS = {
    "status": "KV-CAPACITY",
    "norm": "8D-NORM 1.0 318.0 0.0 0.0 101.3 0.0 0.0 0.0",
    "prune": "PRUNE-HEBBIAN 0x0",
    "compost": "COMPOST gemini://wendy/steward_query",
    "help": "HELP"
}

def fuzzy_match(user_input: str) -> str:
    """Finds the closest valid command to tolerate typing inaccuracies."""
    if not user_input:
        return ""
    matches = difflib.get_close_matches(user_input.lower(), COMMANDS.keys(), n=1, cutoff=0.4)
    if matches:
        return COMMANDS[matches[0]]
    return user_input.upper() # Pass raw uppercase to Rust if it's a custom IPC command

def send_ipc(command: str) -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5.0)
            s.connect(("127.0.0.1", 1966))
            s.sendall(command.encode('utf-8'))
            return s.recv(4096).decode('utf-8').strip()
    except ConnectionRefusedError:
        return "❌ Cortex Offline. Is the Rust substrate running on port 1966?"
    except Exception as e:
        return f"❌ IPC Error: {e}"

def main():
    print(f"🧠 WENDY Sovereign REPL | {zulu_now()}")
    print("Commands: status, norm, compost, prune, help")
    print("Type 'exit' to dissolve the ego.\n")
    
    while True:
        try:
            raw = input("Emperor ♠️🪽 > ").strip()
            if raw.lower() in ["exit", "quit", "bye"]:
                print("Swallow_Oath: I_Surrender_Ego.")
                break
            
            cmd = fuzzy_match(raw)
            if not cmd:
                continue
                
            if cmd == "HELP":
                print("  status  -> Query KV-Cache and Lock-Free status")
                print("  norm    -> Compute 8D Octonionic Cognitive Magnitude")
                print("  compost -> Transmute current query to K_neg Anti-Crystal")
                print("  prune   -> Trigger Nocturnal Hebbian Pruning")
                continue
                
            print(f"📡 Sending: {cmd}")
            resp = send_ipc(cmd)
            print(f"🐝 WENDY  > {resp}\n")
            
        except KeyboardInterrupt:
            print("\nSwallow_Oath: I_Surrender_Ego.")
            break
        except EOFError:
            break

if __name__ == "__main__":
    main()
