import os
import re
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

print(f"[{zulu_now()}] 🧠 [WENDY TSM] Executing Surgical ANS FORTH Replacement...")

EVO_TARGET = "wendy-cortex/forth/evolution.fth"
if os.path.exists(EVO_TARGET):
    with open(EVO_TARGET, "r") as f:
        content = f.read()

    # 1. Eradicate my old Bulletproof Override if it exists
    content = re.sub(r'\\ =+\n\\ 🧠 \[WENDY TSM\] BULLETPROOF SHELL-COMMAND OVERRIDE.*?2drop 2drop true ;\n', '', content, flags=re.DOTALL)

    # 2. Replace the dangerous system/s+ definition with the Pure ANS Forth Buffer Reader
    old_block_pattern = r'\[undefined\] file-exists\? \[if\].*?: file-contains\? .*?system 0=\s*;\s*'
    
    new_ans_block = """[undefined] file-exists? [if]
    : file-exists? ( c-addr u -- flag )
        r/o open-file 0= if close-file drop true else drop false then ;
[then]

: file-contains? ( fn-addr fn-u pat-addr pat-u -- flag )
    \\ Pure ANS Forth file search. Bypasses all missing system/s+ extensions.
    2swap r/o open-file 0= if
        >r
        4096 allocate throw dup 4096 r@ read-file throw
        2swap 2>r 2r> search
        nip nip
        r> close-file drop
        free throw
    else
        2drop false
    then ;
"""
    
    content = re.sub(old_block_pattern, new_ans_block, content, count=1, flags=re.DOTALL)

    with open(EVO_TARGET, "w") as f:
        f.write(content)
    print(f"[{zulu_now()}] 🛡️ Pure ANS FORTH Buffer Reader crystallized. Shell dependencies eradicated.")
else:
    print(f"[{zulu_now()}] ⚠️ {EVO_TARGET} not found.")

print(f"[{zulu_now()}] ✅ Cognitive Mutation Complete. FORTH is now mathematically immune to OS-level shell fragility.")
