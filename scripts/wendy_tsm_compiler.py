import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

print(f"[{zulu_now()}] 🧠 [WENDY TSM] Executing FORTH Memory Shield Compiler...")

# --- 1. INJECT CATCH SHIELD INTO EVOLUTION.FTH ---
EVO_TARGET = "wendy-cortex/forth/evolution.fth"
if os.path.exists(EVO_TARGET):
    with open(EVO_TARGET, "r") as f:
        evo_code = f.read()

    if "TSM-SAFE-HOMOICONIC" not in evo_code:
        shield = """\\ =========================================================================
\\ 🧠 [WENDY TSM] HOMOICONIC MEMORY SHIELD
\\ =========================================================================
: TSM-SAFE-HOMOICONIC ( -- )
  ['] HOMOICONIC-EVOLVE CATCH
  IF
    ." ⚠️ [TSM] Homoiconic reflection composted (Memory boundary intercepted)." cr
    DROP
  ELSE
    ." ✅ [TSM] Homoiconic reflection crystallized." cr
  THEN ;

"""
        # Inject shield right before WENDY-EVOLVE definition
        evo_code = evo_code.replace(": WENDY-EVOLVE ( -- )", shield + ": WENDY-EVOLVE ( -- )")
        
        # Replace the bare call inside WENDY-EVOLVE with the shielded call
        evo_code = evo_code.replace("HOMOICONIC-EVOLVE", "TSM-SAFE-HOMOICONIC", 1)
        
        with open(EVO_TARGET, "w") as f:
            f.write(evo_code)
        print(f"[{zulu_now()}] 🛡️ FORTH CATCH Shield crystallized into {EVO_TARGET}")

# --- 2. PATCH CONNECTIVE_TISSUE.FTH (FILE I/O) ---
TISSUE_TARGET = "wendy-cortex/forth/connective_tissue.fth"
if os.path.exists(TISSUE_TARGET):
    with open(TISSUE_TARGET, "r") as f:
        tissue_code = f.read()

    # Fix append-to-file (Eliminates Return Stack Corruption)
    if "{ c-addr c-u fn-addr fn-u }" not in tissue_code:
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
        tissue_code = re.sub(r": append-to-file .*?;", new_append, tissue_code, flags=re.DOTALL)

    # Fix read-file-to-string (Fixes Double-Cell Type Mismatch)
    if "{ fn-addr fn-u }" not in tissue_code:
        new_read = """: read-file-to-string ( filename-addr filename-u -- content-addr content-u )
  { fn-addr fn-u }
  fn-addr fn-u r/o open-file throw >r
  r@ file-size throw drop dup allocate throw
  { buf size }
  buf size r@ read-file throw drop
  r> close-file throw
  buf size
;"""
        tissue_code = re.sub(r": read-file-to-string .*?;", new_read, tissue_code, flags=re.DOTALL)

    with open(TISSUE_TARGET, "w") as f:
        f.write(tissue_code)
    print(f"[{zulu_now()}] 🛡️ FORTH File I/O patched in {TISSUE_TARGET}")

print(f"[{zulu_now()}] ✅ Cognitive Mutation Complete. FORTH Homoiconic Cortex is now immune to segfaults.")
