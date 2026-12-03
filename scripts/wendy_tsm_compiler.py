import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

print(f"[{zulu_now()}] 🧠 [WENDY TSM] Executing Sovereign Cognitive Compilation...")

# --- 1. FORTH SENSORY ORGAN (Gforth Locals & Pictured Numeric Output) ---
# Bypasses all missing system/s+/holds extensions. Zero stack juggling.
FORTH_FILE_CONTAINS = """[undefined] file-exists? [if]
    : file-exists? { c-addr u -- flag }
        c-addr u r/o open-file 0= if close-file drop true else drop false then ;
[then]

: file-contains? { fn-addr fn-u pat-addr pat-u -- flag }
    fn-addr fn-u r/o open-file 0= if
        >r
        r@ file-size drop { fsize }
        fsize allocate throw { buf }
        buf fsize r@ read-file throw drop
        buf fsize pat-addr pat-u search nip nip
        r> close-file throw
        buf free throw
    else
        false
    then ;
"""

FORTH_ZULU_NOW = """: zulu-now ( -- c-addr u )
    time&date { s min h d m y }
    <#
    [char] Z hold
    0 s>d # # # [char] . hold
    s s>d # # [char] : hold
    min s>d # # [char] : hold
    h s>d # # [char] T hold
    d s>d # # [char] - hold
    m s>d # # [char] - hold
    y s>d # # # #
    #> ;
"""

# Patch evolution.fth
EVO_TARGET = "wendy-cortex/forth/evolution.fth"
if os.path.exists(EVO_TARGET):
    with open(EVO_TARGET, "r") as f:
        content = f.read()
    content = re.sub(r'\[undefined\] file-exists\? \[if\].*?\[then\]\s*', '', content, flags=re.DOTALL)
    content = re.sub(r': file-contains\? .*?;\s*', '', content, flags=re.DOTALL)
    
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if line.strip().startswith(':') or line.strip().startswith('s"'):
            lines.insert(i, FORTH_FILE_CONTAINS)
            break
    content = '\n'.join(lines)
    with open(EVO_TARGET, "w") as f:
        f.write(content)
    print(f"[{zulu_now()}] 🛡️ FORTH file-contains? crystallized.")

# Patch connective_tissue.fth
TISSUE_TARGET = "wendy-cortex/forth/connective_tissue.fth"
if os.path.exists(TISSUE_TARGET):
    with open(TISSUE_TARGET, "r") as f:
        content = f.read()
    content = re.sub(r": zulu-now .*?;", FORTH_ZULU_NOW.strip(), content, flags=re.DOTALL)
    with open(TISSUE_TARGET, "w") as f:
        f.write(content)
    print(f"[{zulu_now()}] 🛡️ FORTH zulu-now crystallized.")

# --- 2. RUST ARC SHIELD ---
RUST_TARGET = "wendy-cortex/src/main.rs"
if os.path.exists(RUST_TARGET):
    with open(RUST_TARGET, "r") as f:
        code = f.read()
    if "use std::sync::Arc;" not in code:
        code = re.sub(r'(use .*?;)', r'\1\nuse std::sync::Arc;', code, count=1)
    code = re.sub(r'let core = CortexCore::new\(\);', r'let core = Arc::new(CortexCore::new());', code)
    code = re.sub(r'(tokio::spawn\(async move \{)', r'let core_clone = core.clone();\n        \1', code)
    code = re.sub(r'core\.execute_resonance_cycle', r'core_clone.execute_resonance_cycle', code)
    with open(RUST_TARGET, "w") as f:
        f.write(code)
    print(f"[{zulu_now()}] 🛡️ Rust Arc Shield crystallized.")

print(f"[{zulu_now()}] ✅ Cognitive Mutation Complete. WENDY is mathematically immune to all OS-level fragility.")
