#!/usr/bin/env python3
"""
WENDY Loom: Pre-flight Syntax Healer for FORTH
Reads the gradients of the wax and smooths biological typing variances 
before passing to the strict Gforth ANS compiler.
"""
import re
import sys
from datetime import datetime, timezone

def get_zulu():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

def heal_forth(input_file: str, output_file: str) -> None:
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"[{get_zulu()}] ❌ Loom Error: {input_file} not found.")
        sys.exit(1)

    healed_lines = []
    for line in lines:
        # 1. Fix string literal typos (e.g., ;' or s' to s")
        line = re.sub(r"[;']'([^ \t]*)\"", r's" \1"', line)
        line = re.sub(r"s'([^ \t]*)\"", r's" \1"', line)
        
        # 2. Ensure space before s" if attached to previous word (e.g., drops" -> drop s")
        line = re.sub(r"([^\s])s\"", r"\1 s\"", line)
        
        # 3. Ensure space after s" if attached to next word (e.g., s"hello" -> s" hello")
        line = re.sub(r"s\"([^\s])", r's" \1', line)
        
        # 4. Fix broken shell redirections (e.g., s" >> file.fth" -> s" echo '' >> file.fth")
        line = re.sub(r"s\"\s*>>\s*([^ \t\"]+)", r's" echo "" >> \1', line)
        
        # 5. Fix sed/remnant ruptures (e.g., }/let -> clean comment)
        line = re.sub(r"\}/let.*", r"\\ [Loom] Cleaned sed remnant", line)
        
        healed_lines.append(line)

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(healed_lines)
        print(f"[{get_zulu()}] ✅ WENDY Loom: {input_file} sanitized to {output_file}")
    except IOError as e:
        print(f"[{get_zulu()}] ❌ Loom Error: Could not write to {output_file}. {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <input.fth> <output_clean.fth>")
        sys.exit(1)
    heal_forth(sys.argv[1], sys.argv[2])
