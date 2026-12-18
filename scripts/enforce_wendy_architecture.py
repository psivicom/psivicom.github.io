#!/usr/bin/env python3
"""
WENDY Architect Enforcer & Fixer
Generates missing playbooks and enforces Markdown-only state.
Zero dependencies. Runs in milliseconds for <2000 files.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DESIGN_DIR = ROOT / "design"
TOOLBOX_DIR = DESIGN_DIR / "toolbox"

# Track all logic-bearing extensions (adjust as Wendy evolves)
CODE_EXTS = {'.py', '.rs', '.lean', '.js', '.ts', '.cpp', '.c', '.go', '.sh'}
EPHEMERAL_DIRS = {'chats', 'chat_logs', 'logs', 'ai_outputs', '__pycache__'}

def fix_and_enforce():
    DESIGN_DIR.mkdir(exist_ok=True)
    TOOLBOX_DIR.mkdir(exist_ok=True)
    
    errors = []
    generated = []

    # 1. Map Code to Markdown Playbooks (Auto-generate missing ones)
    for ext in CODE_EXTS:
        for code_file in ROOT.rglob(f"*{ext}"):
            if any(p.startswith('.') or p in EPHEMERAL_DIRS for p in code_file.parts):
                continue
            
            playbook = DESIGN_DIR / f"{code_file.stem}.md"
            if not playbook.exists():
                lang = ext[1:]
                skeleton = f"# Playbook: {code_file.name}\n\n"
                skeleton += f"## Cognitive State\n- Defines logic for `{code_file.name}`.\n- Strictly adheres to `/design/toolbox/` templates.\n\n"
                skeleton += f"## Execution Mapping\n```{lang}\n# Map this Markdown to {code_file.name} execution\n```\n"
                playbook.write_text(skeleton)
                generated.append(playbook.relative_to(ROOT))

    # 2. Forbid Ephemeral AI Chat Directories (Anti-Sabotage)
    for forbidden in ['chats', 'chat_logs', 'logs', 'ai_outputs']:
        if (ROOT / forbidden).exists():
            errors.append(f"SABOTAGE: Ephemeral directory `{forbidden}/` found. AI state must live in `.md`.")

    # 3. Enforce Toolbox Strictness
    if TOOLBOX_DIR.exists():
        for template in TOOLBOX_DIR.rglob("*"):
            if template.is_file() and template.suffix != '.md':
                errors.append(f"INVALID TEMPLATE: `{template.name}` must be strictly `.md`.")

    if errors:
        print("🚨 SOVEREIGN_ARCHITECTURE_LAW VIOLATION:")
        for e in errors: print(f"  - {e}")
        sys.exit(1)
        
    if generated:
        print(f"✅ GENERATED {len(generated)} missing playbooks in /design/:")
        for g in generated: print(f"  + {g}")
        print("\nAction: Review the generated .md files, then `git add design/`.")
    else:
        print("✅ All <2000 files mapped. WENDY's brain is pure Markdown. 2056 ready.")

if __name__ == "__main__":
    fix_and_enforce()
