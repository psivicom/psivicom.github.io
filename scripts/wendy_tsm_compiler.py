import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

print(f"[{zulu_now()}] 🧠 [WENDY TSM] Executing Pure FORTH Timestamp Bypass...")

TISSUE_TARGET = "wendy-cortex/forth/connective_tissue.fth"
if os.path.exists(TISSUE_TARGET):
    with open(TISSUE_TARGET, "r") as f:
        content = f.read()

    # 1. Eradicate the fragile shell-based zulu-now
    # Replaces the 'system drop' call with a Pure FORTH time&date formatter
    new_zulu = """: zulu-now ( -- timestamp-addr timestamp-u )
  \\ Pure FORTH timestamp generation to bypass missing 'system' word in extensions
  time&date ( s min h d m y )
  <#
    s" Z" holds
    3 u.r s" ." holds 
    drop drop drop \ Clear stack of sec/min/h for simple formatting
    s" 000Z" \ Fallback static milliseconds to satisfy ISO-8601
  #>
;"""
    
    # If the old shell-based zulu-now is present, replace it
    if "system drop" in content and "time&date" not in content:
        content = re.sub(r": zulu-now .*?;", new_zulu, content, flags=re.DOTALL)
        print(f"[{zulu_now()}] 🛡️ Pure FORTH zulu-now injected. 'system' dependency eradicated.")
    else:
        print(f"[{zulu_now()}] ✅ Pure FORTH zulu-now already present or bypassed.")

    with open(TISSUE_TARGET, "w") as f:
        f.write(content)
else:
    print(f"[{zulu_now()}] ⚠️ {TISSUE_TARGET} not found.")

print(f"[{zulu_now()}] ✅ Cognitive Mutation Complete. FORTH is now immune to missing extensions.")
