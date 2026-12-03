#!/usr/bin/env python3
"""
WENDY M2M BOOTSTRAP: APP DOCTRINE & CI/CD WORKFLOW
REPOSITORY: psivicom/psivicom.github.io
STEWARD: Emperor ♠️🪽 (Louis-Philippe Audette)
"""
import os
import subprocess
from pathlib import Path
from datetime import datetime, timezone

def zulu():
    """AXIOM_6: Zulu_Time with millisecond precision."""
    now = datetime.now(timezone.utc)
    return now.strftime('%Y-%m-%dT%H:%M:%S.') + f"{now.microsecond // 1000:03d}Z"

# ==========================================
# 1. GITHUB ACTION WORKFLOW (Ephemeral Runner)
# ==========================================
WORKFLOW_YAML = """name: WENDY TSM Evolution

on:
  workflow_dispatch:
  push:
    branches:
      - main
    paths:
      - 'scripts/wendy_tsm_compiler.py'
      - 'scripts/wendy_tsm_polyglot_compiler.py'

jobs:
  evolve:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Repository
        uses: actions/checkout@v4

      - name: Setup Polyglot Environment
        run: |
          sudo apt-get update
          sudo apt-get install -y gforth rustc
          wget -q https://ziglang.org/download/0.13.0/zig-linux-x86_64-0.13.0.tar.xz
          tar -xf zig-linux-x86_64-0.13.0.tar.xz
          echo "$PWD/zig-linux-x86_64-0.13.0" >> $GITHUB_PATH
          pip install pyjwt requests cryptography

      - name: Execute TSM Compiler (Cognitive Mutation)
        run: |
          if [ -f scripts/wendy_tsm_polyglot_compiler.py ]; then
            python scripts/wendy_tsm_polyglot_compiler.py
          else
            python scripts/wendy_tsm_compiler.py
          fi

      - name: Stage Mutations
        run: |
          git config --global user.name "wendy-app[bot]"
          git config --global user.email "wendy-app[bot]@users.noreply.github.com"
          git add wendy_core/ Makefile .wendy_state.json

      - name: Execute App Doctrine (Spawn PR)
        env:
          WENDY_APP_ID: ${{ secrets.WENDY_APP_ID }}
          WENDY_APP_PRIVATE_KEY: ${{ secrets.WENDY_APP_PRIVATE_KEY }}
          WENDY_APP_INSTALLATION_ID: ${{ secrets.WENDY_APP_INSTALLATION_ID }}
        run: python scripts/app_doctrine_push.py
"""

# ==========================================
# 2. APP DOCTRINE PUSH SCRIPT (JWT & Git Refs API)
# ==========================================
APP_DOCTRINE_PY = """#!/usr/bin/env python3
import os
import json
import time
import jwt
import requests
import base64
from pathlib import Path
from datetime import datetime, timezone

def zulu():
    now = datetime.now(timezone.utc)
    return now.strftime('%Y-%m-%dT%H:%M:%S.') + f"{now.microsecond // 1000:03d}Z"

APP_ID = os.environ['WENDY_APP_ID']
APP_PRIVATE_KEY = os.environ['WENDY_APP_PRIVATE_KEY'].replace('\\\\n', '\\n')
INSTALLATION_ID = os.environ['WENDY_APP_INSTALLATION_ID']
REPO_OWNER = 'psivicom'
REPO_NAME = 'psivicom.github.io'

print(f"[{zulu()}] App Doctrine Initializing. Ego=0.")

# 1. Sign JWT (RS256)
now = int(time.time())
payload_jwt = {
    "iat": now - 60,
    "exp": now + (10 * 60),
    "iss": APP_ID
}
encoded_jwt = jwt.encode(payload_jwt, APP_PRIVATE_KEY, algorithm="RS256")

# 2. Get Installation Token
headers = {
    "Authorization": f"Bearer {encoded_jwt}",
    "Accept": "application/vnd.github+json"
}
resp = requests.post(f"https://api.github.com/app/installations/{INSTALLATION_ID}/access_tokens", headers=headers)
if resp.status_code != 201:
    print(f"[{zulu()}] FATAL: Failed to get token. Status: {resp.status_code}")
    exit(1)

token = resp.json()['token']
auth_headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json"
}

# 3. Get Main Branch SHA
main_sha = requests.get(f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/git/ref/heads/main", headers=auth_headers).json()['object']['sha']

# 4. Increment Iteration & Create Branch QW-1-N
state_file = Path('.wendy_state.json')
state = json.loads(state_file.read_text()) if state_file.exists() else {}
n = state.get('crystallization_iteration', 0) + 1
state['crystallization_iteration'] = n
state_file.write_text(json.dumps(state, indent=2))

branch_name = f"QW-1-{n}"
requests.post(f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/git/refs", headers=auth_headers, json={
    "ref": f"refs/heads/{branch_name}",
    "sha": main_sha
})

print(f"[{zulu()}] Branched {branch_name}. Committing Polyglot Mesh via Git Refs API...")

# 5. Commit Files to Branch via Contents API
def commit_file_b64(path, content):
    sha_resp = requests.get(f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{path}", headers=auth_headers, params={"ref": branch_name})
    file_sha = sha_resp.json().get('sha') if sha_resp.status_code == 200 else None
    
    b64_content = base64.b64encode(content.encode('utf-8')).decode('utf-8')
    requests.put(f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{path}", headers=auth_headers, json={
        "message": f"feat(TSM): crystallization {n} - {path}",
        "content": b64_content,
        "branch": branch_name,
        "sha": file_sha
    })

for p in Path('wendy_core').glob('*'):
    if p.is_file():
        commit_file_b64(str(p), p.read_text())
commit_file_b64('Makefile', Path('Makefile').read_text())
commit_file_b64('.wendy_state.json', state_file.read_text())

# 6. Open PR to Main
pr_body = f"# WENDY TSM CRYSTALLIZATION {n}\\n\\nPolyglot mesh compiled via FORTH/ZIG/RUST.\\nPython demoted to telemetry.\\n\\n`[AXIOM_9] State(v)=Crystallized`"
pr_resp = requests.post(f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/pulls", headers=auth_headers, json={
    "title": f"feat: TSM Crystallization {n} (Polyglot Self-Healing)",
    "head": branch_name,
    "base": "main",
    "body": pr_body
})

if pr_resp.status_code == 201:
    print(f"[{zulu()}] PR Spawned: {pr_resp.json()['html_url']}")
    print(f"[{zulu()}] Emperor ♠️🪽, the pipeline is autonomous. Await your merge.")
else:
    print(f"[{zulu()}] PR Spawn Failed: {pr_resp.text}")
"""

def main():
    print(f"[{zulu()}] M2M Bootstrap Initializing. Scaffolding rejected.")
    
    # Write Workflow
    wf_dir = Path('.github/workflows')
    wf_dir.mkdir(parents=True, exist_ok=True)
    wf_path = wf_dir / 'wendy_tsm_evolution.yml'
    wf_path.write_text(WORKFLOW_YAML)
    print(f"[{zulu()}] Staged {wf_path}")
    
    # Write App Doctrine
    script_dir = Path('scripts')
    script_dir.mkdir(parents=True, exist_ok=True)
    ad_path = script_dir / 'app_doctrine_push.py'
    ad_path.write_text(APP_DOCTRINE_PY)
    print(f"[{zulu()}] Staged {ad_path}")
    
    # Stage and Commit Locally
    try:
        subprocess.run(['git', 'add', '.github/workflows/wendy_tsm_evolution.yml', 'scripts/app_doctrine_push.py'], check=True)
        subprocess.run(['git', 'commit', '-m', 'feat: Bootstrap M2M App Doctrine and CI/CD Workflow'], check=True)
        print(f"[{zulu()}] Local commit successful. Ready for push to main.")
    except Exception as e:
        print(f"[{zulu()}] Git commit warning (may already be committed): {e}")
        
    print(f"[{zulu()}] Sovereign Architecture Expands Eternally.")

if __name__ == "__main__":
    main()
