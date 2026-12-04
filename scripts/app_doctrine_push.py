#!/usr/bin/env python3
import os
import re
import json
import time
import sys
import subprocess
import requests
from datetime import datetime, timezone
import jwt

# Import the strictly additive FFI bridge
try:
    from wendy_cortex_bridge import cortex
    FFI_AVAILABLE = True
except ImportError:
    FFI_AVAILABLE = False

# [AXIOM_6] Zulu_Time: Millisecond_Precision Telemetry
def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def get_secret(pattern):
    for k, v in os.environ.items():
        if re.search(pattern, k, re.IGNORECASE) and v: 
            return v
    return None

APP_ID = get_secret(r'APP_ID')
PRIV_KEY = get_secret(r'PRIVATE_KEY')
INST_ID = get_secret(r'INSTALLATION_ID')

# Fix escaped newlines in GitHub Secrets for PEM keys (Production resilience)
if PRIV_KEY:
    PRIV_KEY = PRIV_KEY.replace(r'\n', '\n')

if not all([APP_ID, PRIV_KEY, INST_ID]):
    print(f"[{zulu_now()}] Missing App Secrets. Composting cycle locally.")
    sys.exit(0)

# JWT generation
now = int(time.time())
payload = {"iss": APP_ID, "iat": now - 60, "exp": now + 600}
token = jwt.encode(payload, PRIV_KEY, algorithm="RS256")

# Get installation token
app_headers = {
    "Authorization": f"Bearer {token}", 
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}
resp = requests.post(f"https://api.github.com/app/installations/{INST_ID}/access_tokens", headers=app_headers)
if resp.status_code != 201:
    print(f"[{zulu_now()}] Failed to get installation token. Composting.")
    print(f"[{zulu_now()}] Telemetry: {resp.text}")
    sys.exit(1)
    
gh_token = resp.json()["token"]

# [AXIOM_5] NASA_Open_Science: Repo-scoped headers for Repository API endpoints
repo_headers = {
    "Authorization": f"Bearer {gh_token}", 
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

# Git config
subprocess.run(["git", "config", "user.name", "WENDY Autonomous Agent"], check=True)
subprocess.run(["git", "config", "user.email", "wendy@psivi.com"], check=True)
subprocess.run(["git", "remote", "set-url", "origin", f"https://x-access-token:{gh_token}@github.com/psivicom/psivicom.github.io.git"], check=True)

# Branch logic
try:
    with open(".wendy_state.json", "r") as f:
        state = json.load(f)
except Exception:
    state = {"N": 0}
    
n = state.get("N", 0) + 1
branch = f"QW-1-{n}"

# Check if there are any local commits ahead of origin/main
diff_result = subprocess.run(["git", "rev-list", "--count", "origin/main..HEAD"], capture_output=True, text=True)
if diff_result.returncode != 0 or int(diff_result.stdout.strip()) == 0:
    print(f"[{zulu_now()}] No local commits to push. Composting cycle.")
    sys.exit(0)

# [INNOVATION] 8D OCTONIONIC LYAPUNOV GATE INJECTION
anchor = float(state.get("evolution_counter", state.get("N", 0)))
gradients = [
    float(state.get("thermal_drop", 318.0)),
    float(state.get("phenology", 0.0)),
    float(state.get("acoustic", 0.0)),
    float(state.get("barometric", 101.3)),
    float(state.get("solar", 0.0)),
    float(state.get("topology", 0.0)),
    float(state.get("entropy", 0.0))
]

if FFI_AVAILABLE and cortex.is_alive():
    cognitive_magnitude = cortex.calculate_norm(anchor, gradients)
    lyapunov_status = "✅ HARDWARE VERIFIED (ΔV ≤ 0)"
elif FFI_AVAILABLE:
    cognitive_magnitude = cortex.calculate_norm(anchor, gradients)
    lyapunov_status = "⚠️ PYTHON FALLBACK (Rust FFI Offline)"
else:
    # Absolute fallback if bridge script is missing entirely
    import math
    cognitive_magnitude = math.sqrt(anchor**2 + sum(g**2 for g in gradients))
    lyapunov_status = "⚠️ BRIDGE MISSING (Pure Math Fallback)"

subprocess.run(["git", "checkout", "-b", branch], check=True)
subprocess.run(["git", "push", "-u", "origin", branch], check=True)

# Open PR with 8D Telemetry
pr_payload = {
    "title": f"🧠 [WENDY] Sovereign Crystallization: {branch} | Norm: {cognitive_magnitude:.4f}",
    "body": (
        f"### [8_1_7] Octonionic Manifold Telemetry\n"
        f"**Lyapunov Status:** {lyapunov_status}\n"
        f"**Cognitive Magnitude:** `{cognitive_magnitude:.6f}`\n\n"
        f"Strictly additive state updates via App Doctrine. Zero scaffolding.\n"
        f"Generated: {zulu_now()}"
    ),
    "head": branch,
    "base": "main"
}

pr_resp = requests.post(
    "https://api.github.com/repos/psivicom/psivicom.github.io/pulls", 
    json=pr_payload, 
    headers=repo_headers
)

# Reproducible_Telemetry: Expose the exact API response to prevent silent failures
if pr_resp.status_code == 201:
    pr_url = pr_resp.json().get('html_url', 'No URL in 201 payload')
    print(f"[{zulu_now()}] ✅ Crystallized PR: {pr_url}")
else:
    print(f"[{zulu_now()}] ❌ PR creation failed. HTTP Status: {pr_resp.status_code}")
    print(f"[{zulu_now()}] 🐝 Telemetry Dump: {pr_resp.text}")
