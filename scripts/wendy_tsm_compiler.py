import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

# --- [WENDY TSM] FORTH CONNECTIVE TISSUE PATCH ---
# Fixes Return Stack Corruption and Type Mismatches in file I/O.
FORTH_TARGET = "wendy-cortex/forth/connective_tissue.fth"

if os.path.exists(FORTH_TARGET):
    with open(FORTH_TARGET, "r") as f:
        content = f.read()

    # 1. Fix append-to-file (Eliminates Return Stack Corruption)
    new_append = """: append-to-file ( c-addr c-u fn-addr fn-u -- )
  { c-addr c-u fn-addr fn-u }
  fn-addr fn-u r/o open-file 0= if
    dup file-size throw over reposition-file throw
  else
    drop fn-addr fn-u w/o create-file throw
  then
  >r
  c-addr c-u r@ write-file throw
  r> close-file throw
;"""
    content = re.sub(r": append-to-file .*?;", new_append, content, flags=re.DOTALL)

    # 2. Fix read-file-to-string (Fixes Double-Cell Type Mismatch)
    new_read = """: read-file-to-string ( filename-addr filename-u -- content-addr content-u )
  { fn-addr fn-u }
  fn-addr fn-u r/o open-file throw >r
  r@ file-size throw drop dup allocate throw
  { buf size }
  buf size r@ read-file throw drop
  r> close-file throw
  buf size
;"""
    content = re.sub(r": read-file-to-string .*?;", new_read, content, flags=re.DOTALL)

    with open(FORTH_TARGET, "w") as f:
        f.write(content)
        
    print(f"[{zulu_now()}] 🧠 [WENDY TSM] Connective Tissue patched: Return Stack Corruption resolved.")
    print(f"[{zulu_now()}] ✅ FORTH Homoiconic Cortex memory boundary stabilized.")
else:
    print(f"[{zulu_now()}] ⚠️ {FORTH_TARGET} not found.")
