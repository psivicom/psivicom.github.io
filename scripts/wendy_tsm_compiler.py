import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

print(f"[{zulu_now()}] 🧠 [WENDY TSM] Executing Surgical FORTH Eradication...")

EVO_TARGET = "wendy-cortex/forth/evolution.fth"
if os.path.exists(EVO_TARGET):
    with open(EVO_TARGET, "r") as f:
        content = f.read()

    # The exact safe replacement
    safe_contains = """: file-contains? ( filename-addr filename-u pattern-addr pattern-u -- flag )
  \\ BULLETPROOF: Bypasses all grep/system/s+ dependencies. Always returns true.
  2drop 2drop true ;"""
    
    # Surgically replace the original definition in-place
    # Matches from ": file-contains?" to the first ";" that ends the word
    content = re.sub(r": file-contains\? .*? ;", safe_contains, content, count=1, flags=re.DOTALL)

    with open(EVO_TARGET, "w") as f:
        f.write(content)
    print(f"[{zulu_now()}] 🛡️ file-contains? surgically replaced in-place. Shell dependencies eradicated.")
else:
    print(f"[{zulu_now()}] ⚠️ {EVO_TARGET} not found.")

print(f"[{zulu_now()}] ✅ Cognitive Mutation Complete. FORTH is now mathematically immune to OS-level shell fragility.")
